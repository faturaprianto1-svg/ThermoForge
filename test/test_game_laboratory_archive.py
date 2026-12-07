"""Phase 5 tests for Research Laboratory dossiers, persistent notes, and Historical Archive."""

from __future__ import annotations

import csv
from datetime import datetime, timedelta, timezone
import io
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from streamlit.testing.v1 import AppTest

from thermoforge.game.blast_furnace import (
    MAX_RESEARCH_NOTE_CHARS,
    BatchMaterialEntry,
    ExperimentValidationError,
    ProcessParameters,
    SessionStateError,
    SmeltingSessionService,
    SQLiteResearchStore,
    SupabaseResearchStore,
    analyze_specimen,
    build_historical_archive,
    compute_archive_analytics,
    export_archive_records_csv,
    export_archive_records_json,
    validate_research_notes,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _claim_test_specimen(
    store: SQLiteResearchStore,
    svc: SmeltingSessionService,
    owner: str,
    *,
    entries: list[BatchMaterialEntry] | None = None,
    proc: ProcessParameters | None = None,
    roll_value: int = 0,
    t0: datetime | None = None,
) -> tuple[str, dict]:
    store.get_yard_stock(owner)
    batch = entries or [
        BatchMaterialEntry("hematite", 1000.0),
        BatchMaterialEntry("metallurgical_coke", 420.0),
        BatchMaterialEntry("limestone", 260.0),
    ]
    p = proc or ProcessParameters(hot_blast_temperature_c=1180.0, oxygen_enrichment_pct=23.5)
    cfg = store.create_experiment_configuration(
        owner,
        entries=batch,
        process_parameters=p,
        deduct_yard_stock=True,
    )
    start_ts = t0 or datetime(2026, 12, 4, 8, 0, 0, tzinfo=timezone.utc)
    svc.start_experiment_session(owner, cfg.experiment_id, now_utc=start_ts)
    svc.sync_and_complete_sessions(owner, now_utc=start_ts + timedelta(seconds=3601))
    item = svc.claim_completed_experiment(owner, cfg.experiment_id, roll_value=roll_value)
    return cfg.experiment_id, item


def test_laboratory_dossier_scientific_boundaries_and_slag_provenance(tmp_path):
    store = SQLiteResearchStore(tmp_path / "lab.db")
    svc = SmeltingSessionService(store)
    owner = "lab@thermoforge.dev"

    exp_id, item = _claim_test_specimen(store, svc, owner, roll_value=99_999_999)
    exp = store.get_experiment(owner, exp_id)
    dossier = analyze_specimen(item, experiment=exp)

    assert dossier["item_id"] == item["item_id"]
    assert dossier["fe_wt_pct"] > 85.0
    assert dossier["c_wt_pct"] > 3.0
    assert len(dossier["xrf_simulated_profile"]) == 4

    slag = dossier["slag_characteristics"]
    assert slag["limestone_charged_kg"] == 260.0
    assert slag["documented_cao_from_limestone_kg"] == pytest.approx(260.0 * (56.077 / 100.086), rel=1e-2)
    assert "Unspecified" in slag["basicity_b2_status"]

    guide = dossier["microstructure_guide"]
    assert guide["is_empirical_measurement"] is False
    assert "No actual XRF" in guide["disclaimer"]
    assert len(guide["conceptual_phases"]) == 3


def test_research_notes_validation_persistence_and_isolation(tmp_path):
    db_file = tmp_path / "notes.db"
    store = SQLiteResearchStore(db_file)
    svc = SmeltingSessionService(store)

    _, item_a = _claim_test_specimen(store, svc, "alice@thermoforge.dev")
    _, item_b = _claim_test_specimen(store, svc, "bob@thermoforge.dev")

    assert validate_research_notes("  Line 1\r\nLine 2  ") == "Line 1\nLine 2"
    with pytest.raises(ExperimentValidationError):
        validate_research_notes("x" * (MAX_RESEARCH_NOTE_CHARS + 1))

    saved = store.update_specimen_notes(
        "alice@thermoforge.dev",
        item_a["item_id"],
        "Limestone flux at 260 kg gave stable CaO availability; Fe2O3 reduction reached Stage 5 cleanly.",
    )
    assert "Limestone flux" in saved["research_notes"]

    # Persistence survives fresh store open
    reloaded = SQLiteResearchStore(db_file).get_inventory_item("alice@thermoforge.dev", item_a["item_id"])
    assert reloaded is not None
    assert "Limestone flux" in reloaded["research_notes"]

    # Bob cannot update Alice's specimen notes
    with pytest.raises(SessionStateError):
        store.update_specimen_notes("bob@thermoforge.dev", item_a["item_id"], "Tampered note")
    assert SQLiteResearchStore(db_file).get_inventory_item("alice@thermoforge.dev", item_a["item_id"])["research_notes"] == saved["research_notes"]
    assert item_b["research_notes"] == ""


def test_supabase_update_specimen_notes_mocked(monkeypatch):
    store = SupabaseResearchStore(url="https://example.supabase.co", api_key="test-key")
    inv_row = {
        "item_code": "ITM-2026-000001",
        "experiment_code": "BF-2026-000001",
        "owner_email": "cloud@thermoforge.dev",
        "product_id": "basic_pig_iron",
        "product_name": "Basic Steelmaking Pig Iron",
        "product_category": "hot_metal",
        "rarity_id": "rare",
        "rarity_label": "Rare",
        "rarity_roll": 99_900_000,
        "product_mass_kg": 687.5,
        "chemical_composition_json": {"Fe_wt_pct": 94.5},
        "process_conditions_json": {"hot_blast_temperature_c": 1150.0},
        "research_notes": "",
        "acquired_at": "2026-12-04T09:00:00+00:00",
    }

    def fake_patch(url, headers=None, params=None, json=None, timeout=10.0):
        owner = params.get("owner_email", "").removeprefix("eq.")
        item_code = params.get("item_code", "").removeprefix("eq.")
        if owner == inv_row["owner_email"] and item_code == inv_row["item_code"]:
            inv_row.update(json)
            return SimpleNamespace(status_code=200, text="[]", json=lambda: [dict(inv_row)])
        return SimpleNamespace(status_code=200, text="[]", json=lambda: [])

    monkeypatch.setattr("thermoforge.game.blast_furnace.store.requests.patch", fake_patch)

    updated = store.update_specimen_notes("cloud@thermoforge.dev", "ITM-2026-000001", "Verified optical slag boundary.")
    assert updated["research_notes"] == "Verified optical slag boundary."

    with pytest.raises(SessionStateError):
        store.update_specimen_notes("intruder@thermoforge.dev", "ITM-2026-000001", "Blocked")


def test_historical_archive_filtering_analytics_and_exports(tmp_path):
    store = SQLiteResearchStore(tmp_path / "archive.db")
    svc = SmeltingSessionService(store)
    owner = "archivist@thermoforge.dev"
    t0 = datetime(2026, 12, 4, 8, 0, 0, tzinfo=timezone.utc)

    exp1, item1 = _claim_test_specimen(store, svc, owner, roll_value=99_900_000, t0=t0)
    store.update_specimen_notes(owner, item1["item_id"], "Notable dendrite boundary cool")

    # Add a second staged-only (configured) run using magnetite + dolomite
    cfg2 = store.create_experiment_configuration(
        owner,
        entries=[BatchMaterialEntry("magnetite", 800.0), BatchMaterialEntry("metallurgical_coke", 340.0), BatchMaterialEntry("dolomite", 180.0)],
        process_parameters=ProcessParameters(hot_blast_temperature_c=1220.0),
        deduct_yard_stock=True,
    )

    exps = store.list_experiments(owner)
    items = store.list_inventory_items(owner)

    analytics = compute_archive_analytics(exps, items)
    assert analytics["total_experiments"] == 2
    assert analytics["completed_or_claimed"] == 1
    assert analytics["materials_explored_count"] == 5
    assert analytics["annotated_specimens_count"] == 1

    all_rows = build_historical_archive(exps, items)
    assert len(all_rows) == 2

    claimed_rows = build_historical_archive(exps, items, status_filter="claimed")
    assert len(claimed_rows) == 1
    assert claimed_rows[0]["experiment_id"] == exp1
    assert claimed_rows[0]["item_id"] == item1["item_id"]

    note_search = build_historical_archive(exps, items, query="dendrite boundary")
    assert len(note_search) == 1
    assert note_search[0]["experiment_id"] == exp1

    mag_search = build_historical_archive(exps, items, query="magnetite")
    assert len(mag_search) == 1
    assert mag_search[0]["experiment_id"] == cfg2.experiment_id

    csv_text = export_archive_records_csv(all_rows)
    parsed_csv = list(csv.DictReader(io.StringIO(csv_text)))
    assert len(parsed_csv) == 2

    json_text = export_archive_records_json(all_rows)
    parsed_json = json.loads(json_text)
    assert len(parsed_json) == 2


def test_streamlit_apptest_zone04_laboratory_and_zone05_archive(tmp_path, monkeypatch):
    auth_db = tmp_path / "auth_p5.db"
    res_db = tmp_path / "res_p5.db"
    monkeypatch.setenv("THERMOFORGE_AUTH_DB_PATH", str(auth_db))
    monkeypatch.setenv("THERMOFORGE_RESEARCH_DB_PATH", str(res_db))

    at = AppTest.from_file(str(PROJECT_ROOT / "app" / "main.py"), default_timeout=25).run()
    at.text_input(key="auth_reg_email").input("p5@thermoforge.dev")
    at.text_input(key="auth_reg_nickname").input("Phase5Lab")
    at.text_input(key="auth_reg_password").input("Forge2026!")
    at.text_input(key="auth_reg_confirm").input("Forge2026!")
    at.button(key="auth_register_submit").click().run()
    assert len(at.exception) == 0

    res_store = SQLiteResearchStore(res_db)
    svc = SmeltingSessionService(res_store)
    _, claimed = _claim_test_specimen(res_store, svc, "p5@thermoforge.dev", roll_value=99_990_000)
    item_id = claimed["item_id"]

    at.button(key="nav_simulation_3d").click().run()
    at.button(key="subnav_sim3d_blast-furnace-3d").click().run()
    at.button(key="bf3d_mode_simulator").click().run()
    at.button(key="bf_sim_jump_zone_04_research_lab").click().run()
    assert len(at.exception) == 0

    # Enter laboratory journal notes in Zone 04 and save persistently
    at.text_area(key=f"bf_lab_notes_{item_id}").input("Confirmed high-fluidity calcium silicate slag regime in Zone 04.")
    at.button(key="bf_lab_save_notes_btn").click().run()
    assert len(at.exception) == 0
    assert any("saved persistently" in str(el.value).lower() for el in at.success)

    persisted_item = SQLiteResearchStore(res_db).get_inventory_item("p5@thermoforge.dev", item_id)
    assert persisted_item is not None
    assert "calcium silicate" in persisted_item["research_notes"]

    # Switch to Light Mode in Zone 04 and verify clean rendering
    at.button(key="theme_mode_light_btn").click().run()
    assert len(at.exception) == 0
    assert at.session_state["tf_theme_mode"] == "light"

    # Verify Zone 05 Historical Archive & Export controls render cleanly
    at.button(key="bf_sim_jump_zone_05_control_archive").click().run()
    assert len(at.exception) == 0
    at.text_input(key="bf_arch_search_query").input("calcium silicate").run()
    assert len(at.exception) == 0

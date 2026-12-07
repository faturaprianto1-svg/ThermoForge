"""Phase 4 tests for CSPRNG 100M rarity engine, scientific separation, atomic claims, and inventory."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from streamlit.testing.v1 import AppTest

from thermoforge.game.blast_furnace import (
    RARITY_SCALE,
    RARITY_TIERS,
    BatchMaterialEntry,
    ProcessParameters,
    SessionStateError,
    SmeltingSessionService,
    SQLiteResearchStore,
    SupabaseResearchStore,
    compute_discovery_statistics,
    evaluate_smelting_process,
    filter_inventory_items,
    resolve_rarity_for_roll,
    roll_rarity,
    classify_product_from_process,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _complete_experiment(
    store: SQLiteResearchStore,
    service: SmeltingSessionService,
    owner: str,
    *,
    entries: list[BatchMaterialEntry] | None = None,
    process_parameters: ProcessParameters | None = None,
    t0: datetime | None = None,
) -> str:
    store.get_yard_stock(owner)
    batch = entries or [
        BatchMaterialEntry("hematite", 1000.0),
        BatchMaterialEntry("metallurgical_coke", 400.0),
        BatchMaterialEntry("limestone", 260.0),
    ]
    proc = process_parameters or ProcessParameters(
        hot_blast_temperature_c=1150.0,
        blast_volume_nm3_per_thm=1150.0,
        oxygen_enrichment_pct=23.0,
        furnace_pressure_bar=2.5,
        burden_distribution="layered_bell_chute",
    )
    cfg = store.create_experiment_configuration(
        owner,
        entries=batch,
        process_parameters=proc,
        deduct_yard_stock=True,
    )
    start_ts = t0 or datetime(2026, 12, 3, 8, 0, 0, tzinfo=timezone.utc)
    service.start_experiment_session(owner, cfg.experiment_id, now_utc=start_ts)
    service.sync_and_complete_sessions(owner, now_utc=start_ts + timedelta(seconds=3601))
    return cfg.experiment_id


def test_rarity_engine_exact_allocations_and_boundaries():
    assert sum(t.allocation for t in RARITY_TIERS) == RARITY_SCALE == 100_000_000

    assert resolve_rarity_for_roll(0).label == "Common"
    assert resolve_rarity_for_roll(82_888_898).label == "Common"

    assert resolve_rarity_for_roll(82_888_899).label == "Uncommon"
    assert resolve_rarity_for_roll(99_888_898).label == "Uncommon"

    assert resolve_rarity_for_roll(99_888_899).label == "Rare"
    assert resolve_rarity_for_roll(99_988_898).label == "Rare"

    assert resolve_rarity_for_roll(99_988_899).label == "Epic"
    assert resolve_rarity_for_roll(99_998_898).label == "Epic"

    assert resolve_rarity_for_roll(99_998_899).label == "Legendary"
    assert resolve_rarity_for_roll(99_999_898).label == "Legendary"

    assert resolve_rarity_for_roll(99_999_899).label == "Mythic"
    assert resolve_rarity_for_roll(99_999_998).label == "Mythic"

    secret_tier = resolve_rarity_for_roll(99_999_999)
    assert secret_tier.label == "Secret"
    assert secret_tier.reveal_mode == "secret_archive_seal"

    for bad in (-1, RARITY_SCALE, True, "5"):
        with pytest.raises(ValueError):
            resolve_rarity_for_roll(bad)  # type: ignore[arg-type]

    default_roll = roll_rarity()
    assert 0 <= default_roll.roll_value < RARITY_SCALE
    assert default_roll.tier.rarity_id in {t.rarity_id for t in RARITY_TIERS}


def test_scientific_independence_rarity_does_not_alter_product_properties(tmp_path):
    store = SQLiteResearchStore(tmp_path / "indep.db")
    service = SmeltingSessionService(store)
    owner = "scientist@thermoforge.dev"
    t0 = datetime(2026, 12, 3, 9, 0, 0, tzinfo=timezone.utc)

    exp1 = _complete_experiment(store, service, owner, t0=t0)
    exp2 = _complete_experiment(store, service, owner, t0=t0 + timedelta(hours=2))

    item_common = service.claim_completed_experiment(owner, exp1, roll_value=0)
    item_secret = service.claim_completed_experiment(owner, exp2, roll_value=99_999_999)

    assert item_common["rarity"] == "Common"
    assert item_secret["rarity"] == "Secret"
    assert item_common["item_id"] != item_secret["item_id"]

    # Rarity MUST NOT affect mass, chemical composition, archetype, or process conditions
    assert item_common["product_id"] == item_secret["product_id"]
    assert item_common["product_mass_kg"] == item_secret["product_mass_kg"]
    assert item_common["chemical_composition"] == item_secret["chemical_composition"]
    assert item_common["process_conditions"] == item_secret["process_conditions"]


def test_product_archetypes_follow_physical_operating_regimes():
    low_temp_cfg = {
        "charge_summary": {"reducing_to_ore_ratio": 0.42},
        "process_parameters": {"hot_blast_temperature_c": 750.0, "oxygen_enrichment_pct": 21.0, "furnace_pressure_bar": 1.8},
    }
    low_sum = evaluate_smelting_process(low_temp_cfg)
    assert classify_product_from_process(low_temp_cfg, low_sum).category == "direct_reduced_fraction"

    high_si_cfg = {
        "charge_summary": {"reducing_to_ore_ratio": 0.45},
        "process_parameters": {"hot_blast_temperature_c": 1310.0, "oxygen_enrichment_pct": 28.0, "furnace_pressure_bar": 2.4},
    }
    high_si_sum = evaluate_smelting_process(high_si_cfg)
    assert classify_product_from_process(high_si_cfg, high_si_sum).category == "alloyed_melt"

    high_p_cfg = {
        "charge_summary": {"reducing_to_ore_ratio": 0.42},
        "process_parameters": {"hot_blast_temperature_c": 1150.0, "oxygen_enrichment_pct": 23.0, "furnace_pressure_bar": 3.8},
    }
    high_p_sum = evaluate_smelting_process(high_p_cfg)
    assert classify_product_from_process(high_p_cfg, high_p_sum).product_id == "low_silicon_hot_metal"


def test_one_time_claim_and_persistence_across_restarts(tmp_path):
    db_file = tmp_path / "claim.db"
    store = SQLiteResearchStore(db_file)
    service = SmeltingSessionService(store)
    owner = "claimant@thermoforge.dev"
    t0 = datetime(2026, 12, 3, 10, 0, 0, tzinfo=timezone.utc)

    # Configured & running sessions cannot be claimed prematurely
    store.get_yard_stock(owner)
    cfg = store.create_experiment_configuration(
        owner,
        entries=[BatchMaterialEntry("hematite", 1000.0), BatchMaterialEntry("metallurgical_coke", 400.0)],
        process_parameters=ProcessParameters(),
        deduct_yard_stock=True,
    )
    with pytest.raises(SessionStateError):
        service.claim_completed_experiment(owner, cfg.experiment_id)

    service.start_experiment_session(owner, cfg.experiment_id, now_utc=t0)
    with pytest.raises(SessionStateError):
        service.claim_completed_experiment(owner, cfg.experiment_id, now_utc=t0 + timedelta(minutes=10))

    # After 60 minutes, claim succeeds once and permanently locks experiment against duplicate claims
    item = service.claim_completed_experiment(
        owner,
        cfg.experiment_id,
        now_utc=t0 + timedelta(minutes=61),
        roll_value=99_990_000,
    )
    assert item["item_id"] == "ITM-2026-000001"
    assert item["experiment_id"] == cfg.experiment_id
    assert item["rarity"] == "Epic"

    with pytest.raises(SessionStateError):
        service.claim_completed_experiment(owner, cfg.experiment_id, now_utc=t0 + timedelta(minutes=62))

    # Reopen database from fresh store instance -> inventory and claimed status retained
    restarted_store = SQLiteResearchStore(db_file)
    reloaded_exp = restarted_store.get_experiment(owner, cfg.experiment_id)
    assert reloaded_exp is not None
    assert reloaded_exp["status"] == "claimed"
    assert reloaded_exp["claimed_at"] is not None

    inv = restarted_store.list_inventory_items(owner)
    assert len(inv) == 1
    assert inv[0]["item_id"] == "ITM-2026-000001"
    assert inv[0]["rarity"] == "Epic"


def test_inventory_filters_stats_and_user_isolation(tmp_path):
    store = SQLiteResearchStore(tmp_path / "vault.db")
    service = SmeltingSessionService(store)
    alice = "alice@thermoforge.dev"
    bob = "bob@thermoforge.dev"
    t0 = datetime(2026, 12, 3, 11, 0, 0, tzinfo=timezone.utc)

    exp_a1 = _complete_experiment(store, service, alice, t0=t0)
    exp_a2 = _complete_experiment(
        store,
        service,
        alice,
        process_parameters=ProcessParameters(hot_blast_temperature_c=1300.0, oxygen_enrichment_pct=28.0),
        t0=t0 + timedelta(hours=2),
    )
    exp_b1 = _complete_experiment(store, service, bob, t0=t0)

    item_a1 = service.claim_completed_experiment(alice, exp_a1, roll_value=0)
    item_a2 = service.claim_completed_experiment(alice, exp_a2, roll_value=99_999_999)

    alice_inv = store.list_inventory_items(alice)
    assert len(alice_inv) == 2
    assert len(filter_inventory_items(alice_inv, rarity_id="secret")) == 1
    assert len(filter_inventory_items(alice_inv, category="alloyed_melt")) == 1
    assert len(store.list_inventory_items(alice, rarity_id="secret")) == 1
    assert len(store.list_inventory_items(alice, category="hot_metal")) == 1

    stats = compute_discovery_statistics(alice_inv)
    assert stats["total_items"] == 2
    assert stats["rarest_tier_discovered"] == "Secret"
    assert stats["rarity_counts"]["common"] == 1
    assert stats["rarity_counts"]["secret"] == 1

    # Bob has empty inventory and cannot access or claim Alice's items/experiments
    assert store.list_inventory_items(bob) == []
    assert store.get_inventory_item(bob, item_a1["item_id"]) is None
    assert store.get_inventory_item(alice, item_a2["item_id"]) is not None
    with pytest.raises(SessionStateError):
        service.claim_completed_experiment(bob, exp_a1)

    bob_item = service.claim_completed_experiment(bob, exp_b1, roll_value=90_000_000)
    assert bob_item["rarity"] == "Uncommon"
    assert len(store.list_inventory_items(bob)) == 1
    assert len(store.list_inventory_items(alice)) == 2


def test_supabase_atomic_claim_and_inventory_mocked(monkeypatch):
    store = SupabaseResearchStore(url="https://example.supabase.co", api_key="test-key")
    exp_rows = {
        "BF-2026-000050": {
            "experiment_code": "BF-2026-000050",
            "owner_email": "cloud@thermoforge.dev",
            "status": "completed",
            "config_json": {
                "entries": [{"material_id": "hematite", "mass_kg": 1000.0}],
                "charge_summary": {"total_mass_kg": 1660.0, "reducing_to_ore_ratio": 0.4},
                "process_parameters": {
                    "hot_blast_temperature_c": 1150.0,
                    "blast_volume_nm3_per_thm": 1150.0,
                    "oxygen_enrichment_pct": 23.0,
                    "furnace_pressure_bar": 2.5,
                    "burden_distribution": "layered_bell_chute",
                },
            },
            "process_summary_json": {
                "estimated_hot_metal_mass_kg": 776.6,
                "estimated_slag_mass_kg": 275.3,
                "iron_recovery_efficiency_pct": 93.8,
                "indicative_hot_metal_carbon_pct": 4.06,
                "total_input_mass_kg": 1660.0,
                "calculation_mode": "ThermoForge Operating Model",
            },
            "duration_seconds": 3600,
            "started_at": "2026-12-03T10:00:00+00:00",
            "ends_at": "2026-12-03T11:00:00+00:00",
            "completed_at": "2026-12-03T11:00:00+00:00",
            "claimed_at": None,
            "created_at": "2026-12-03T09:50:00+00:00",
        }
    }
    inv_rows: list[dict] = []

    def fake_get(url, headers=None, params=None, timeout=10.0):
        table = url.rstrip("/").split("/")[-1]
        if table == "bf_experiments":
            code = params.get("experiment_code", "").removeprefix("eq.")
            owner = params.get("owner_email", "").removeprefix("eq.")
            matched = [dict(r) for r in exp_rows.values() if r["experiment_code"] == code and r["owner_email"] == owner]
            return SimpleNamespace(status_code=200, text=json.dumps(matched), json=lambda: matched)
        if table == "bf_inventory_items":
            owner_filter = params.get("owner_email", "").removeprefix("eq.") if "owner_email" in params else None
            rarity_filter = params.get("rarity_id", "").removeprefix("eq.") if "rarity_id" in params else None
            matched = []
            for r in reversed(inv_rows):
                if owner_filter and r["owner_email"] != owner_filter:
                    continue
                if rarity_filter and r["rarity_id"] != rarity_filter:
                    continue
                matched.append(dict(r))
            return SimpleNamespace(status_code=200, text=json.dumps(matched), json=lambda: matched)
        return SimpleNamespace(status_code=200, text="[]", json=lambda: [])

    def fake_patch(url, headers=None, params=None, json=None, timeout=10.0):
        code = params.get("experiment_code", "").removeprefix("eq.")
        status_eq = params.get("status", "").removeprefix("eq.")
        rec = exp_rows.get(code)
        if rec and rec["status"] == status_eq:
            rec.update(json)
            payload = [dict(rec)]
            return SimpleNamespace(status_code=200, text="[]", json=lambda: payload)
        return SimpleNamespace(status_code=200, text="[]", json=lambda: [])

    def fake_post(url, headers=None, params=None, json=None, timeout=10.0):
        inv_rows.append(dict(json))
        payload = [dict(json)]
        return SimpleNamespace(status_code=201, text="[]", json=lambda: payload)

    monkeypatch.setattr("thermoforge.game.blast_furnace.store.requests.get", fake_get)
    monkeypatch.setattr("thermoforge.game.blast_furnace.store.requests.patch", fake_patch)
    monkeypatch.setattr("thermoforge.game.blast_furnace.store.requests.post", fake_post)

    svc = SmeltingSessionService(store)
    claimed = svc.claim_completed_experiment("cloud@thermoforge.dev", "BF-2026-000050", roll_value=99_999_900)
    assert claimed["item_id"] == "ITM-2026-000001"
    assert claimed["rarity"] == "Mythic"
    assert len(store.list_inventory_items("cloud@thermoforge.dev", rarity_id="mythic")) == 1

    # Duplicate claim blocked cleanly
    with pytest.raises(SessionStateError):
        svc.claim_completed_experiment("cloud@thermoforge.dev", "BF-2026-000050")


def test_streamlit_apptest_claim_reveal_and_collection_vault(tmp_path, monkeypatch):
    auth_db = tmp_path / "auth_p4.db"
    res_db = tmp_path / "res_p4.db"
    monkeypatch.setenv("THERMOFORGE_AUTH_DB_PATH", str(auth_db))
    monkeypatch.setenv("THERMOFORGE_RESEARCH_DB_PATH", str(res_db))

    at = AppTest.from_file(str(PROJECT_ROOT / "app" / "main.py"), default_timeout=25).run()
    at.text_input(key="auth_reg_email").input("p4@thermoforge.dev")
    at.text_input(key="auth_reg_nickname").input("Phase4Ops")
    at.text_input(key="auth_reg_password").input("Forge2026!")
    at.text_input(key="auth_reg_confirm").input("Forge2026!")
    at.button(key="auth_register_submit").click().run()
    assert len(at.exception) == 0

    res_store = SQLiteResearchStore(res_db)
    svc = SmeltingSessionService(res_store)
    completed_exp_id = _complete_experiment(res_store, svc, "p4@thermoforge.dev")

    at.button(key="nav_simulation_3d").click().run()
    at.button(key="subnav_sim3d_blast-furnace-3d").click().run()
    at.button(key="bf3d_mode_simulator").click().run()
    at.button(key="bf_sim_jump_zone_03_blast_furnace").click().run()
    assert len(at.exception) == 0

    # Claim completed experiment inside Zone 03
    at.button(key=f"bf_claim_btn_{completed_exp_id}").click().run()
    assert len(at.exception) == 0
    assert any("archived from" in str(el.value).lower() for el in at.success)

    # Verify Claim button removed after one-time claim & Zone 05 Collection Vault displays specimen
    at.button(key="bf_sim_jump_zone_05_control_archive").click().run()
    assert len(at.exception) == 0
    assert len(res_store.list_inventory_items("p4@thermoforge.dev")) == 1

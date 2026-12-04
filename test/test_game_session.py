"""Phase 3 tests for 5-stage smelting calculations, server-UTC timers, locks, and isolation."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from types import SimpleNamespace

import pytest

from thermoforge.game.blast_furnace import (
    DEFAULT_SMELTING_DURATION_SECONDS,
    BatchMaterialEntry,
    ProcessParameters,
    SessionStateError,
    SmeltingSessionService,
    SQLiteResearchStore,
    SupabaseResearchStore,
    compute_smelting_snapshot,
    evaluate_smelting_process,
    stage_for_progress,
)


def _seed_configured_experiment(
    store: SQLiteResearchStore,
    owner: str,
    *,
    entries: list[BatchMaterialEntry] | None = None,
    process_parameters: ProcessParameters | None = None,
) -> str:
    store.get_yard_stock(owner)
    batch = entries or [
        BatchMaterialEntry("hematite", 1000.0),
        BatchMaterialEntry("metallurgical_coke", 500.0),
        BatchMaterialEntry("limestone", 300.0),
    ]
    proc = process_parameters or ProcessParameters(
        hot_blast_temperature_c=1150.0,
        blast_volume_nm3_per_thm=1150.0,
        oxygen_enrichment_pct=23.0,
        furnace_pressure_bar=2.5,
        burden_distribution="central_coke_enriched",
    )
    cfg = store.create_experiment_configuration(
        owner,
        entries=batch,
        process_parameters=proc,
        deduct_yard_stock=True,
    )
    return cfg.experiment_id


def test_five_stage_mapping_and_visual_cues():
    cases = [
        (0.00, 1, "CHARGING", True, False, False, False, False),
        (0.119, 1, "CHARGING", True, False, False, False, False),
        (0.12, 2, "PREHEATING", False, True, False, False, False),
        (0.299, 2, "PREHEATING", False, True, False, False, False),
        (0.30, 3, "REDUCTION", False, True, True, False, False),
        (0.599, 3, "REDUCTION", False, True, True, False, False),
        (0.60, 4, "MELTING", False, True, True, True, False),
        (0.849, 4, "MELTING", False, True, True, True, False),
        (0.85, 5, "TAPPING", False, True, True, True, True),
        (1.00, 5, "TAPPING", False, True, True, True, True),
    ]
    for frac, idx, code, rot, blast, red, drip, tap in cases:
        st = stage_for_progress(frac)
        assert st.index == idx
        assert st.code == code
        vis = st.visual_state
        assert vis["rotate_chute"] is rot
        assert vis["show_blast"] is blast
        assert vis["show_reduction_band"] is red
        assert vis["show_drip"] is drip
        assert vis["show_tap"] is tap


def test_deterministic_process_summary_and_honest_unspecified_fallback(tmp_path):
    store = SQLiteResearchStore(tmp_path / "proc.db")
    exp_id = _seed_configured_experiment(
        store,
        "alpha@thermoforge.dev",
        entries=[
            BatchMaterialEntry("hematite", 1000.0),
            BatchMaterialEntry("metallurgical_coke", 400.0),
            BatchMaterialEntry("limestone", 260.0),
        ],
    )
    exp = store.get_experiment("alpha@thermoforge.dev", exp_id)
    assert exp is not None

    s1 = evaluate_smelting_process(exp["config"])
    s2 = evaluate_smelting_process(exp["config"])
    assert s1 == s2
    assert s1["estimated_hot_metal_mass_kg"] > 500.0
    assert s1["estimated_slag_mass_kg"] > 100.0
    assert s1["unspecified_iron_feed_kg"] == 0.0
    assert s1["operating_model_status"] == "evaluated"

    # Commercial material ("iron_ore_sinter" has Unspecified iron content) + off-nominal ratio
    # triggers honest fallback without mutating configured entries
    exp_sinter = _seed_configured_experiment(
        store,
        "alpha@thermoforge.dev",
        entries=[
            BatchMaterialEntry("iron_ore_sinter", 600.0),
            BatchMaterialEntry("coal", 50.0),
            BatchMaterialEntry("limestone", 50.0),
        ],
    )
    raw_cfg = store.get_experiment("alpha@thermoforge.dev", exp_sinter)["config"]
    fallback = evaluate_smelting_process(raw_cfg)
    assert fallback["unspecified_iron_feed_kg"] == 600.0
    assert "Simplified Educational Process Model" in fallback["calculation_mode"]
    assert any("Unspecified" in note for note in fallback["assumptions"])


def test_server_utc_session_persistence_and_reload_recovery(tmp_path):
    db_file = tmp_path / "sessions.db"
    store = SQLiteResearchStore(db_file)
    service = SmeltingSessionService(store)

    exp_id = _seed_configured_experiment(store, "researcher@thermoforge.dev")
    t0 = datetime(2026, 12, 3, 10, 0, 0, tzinfo=timezone.utc)

    started = service.start_experiment_session(
        "researcher@thermoforge.dev",
        exp_id,
        duration_seconds=DEFAULT_SMELTING_DURATION_SECONDS,
        now_utc=t0,
    )
    assert started["status"] == "running"
    assert started["duration_seconds"] == 3600
    assert started["started_at"] == "2026-12-03T10:00:00+00:00"
    assert started["ends_at"] == "2026-12-03T11:00:00+00:00"
    assert started["snapshot"]["stage"]["code"] == "CHARGING"

    # Simulate fresh browser reload & new store/service instance after 20 min (33.3% -> Reduction)
    reopened_service = SmeltingSessionService(SQLiteResearchStore(db_file))
    mid_view = reopened_service.sync_user_sessions(
        "researcher@thermoforge.dev",
        now_utc=t0 + timedelta(minutes=20),
    )
    assert mid_view["newly_completed"] == []
    assert mid_view["active_experiment"]["experiment_id"] == exp_id
    snap_mid = mid_view["active_snapshot"]
    assert snap_mid["elapsed_seconds"] == 1200
    assert snap_mid["remaining_seconds"] == 2400
    assert snap_mid["remaining_mmss"] == "40:00"
    assert snap_mid["stage"]["code"] == "REDUCTION"
    assert snap_mid["visual_state"]["show_reduction_band"] is True

    # Simulate checking at 45 min (75% -> Melting with molten droplets)
    melt_view = reopened_service.sync_user_sessions(
        "researcher@thermoforge.dev",
        now_utc=t0 + timedelta(minutes=45),
    )
    assert melt_view["active_snapshot"]["stage"]["code"] == "MELTING"
    assert melt_view["active_snapshot"]["visual_state"]["show_drip"] is True

    # Simulate browser reopen 65 min later -> automatically finalized atomically
    done_view = reopened_service.sync_user_sessions(
        "researcher@thermoforge.dev",
        now_utc=t0 + timedelta(minutes=65),
    )
    assert done_view["active_experiment"] is None
    assert len(done_view["newly_completed"]) == 1
    assert done_view["newly_completed"][0]["experiment_id"] == exp_id
    assert done_view["newly_completed"][0]["status"] == "completed"
    assert done_view["newly_completed"][0]["completed_at"] == "2026-12-03T11:05:00+00:00"


def test_single_furnace_lock_and_no_duplicate_completion(tmp_path):
    store = SQLiteResearchStore(tmp_path / "lock.db")
    service = SmeltingSessionService(store)

    exp1 = _seed_configured_experiment(store, "ops@thermoforge.dev")
    exp2 = _seed_configured_experiment(store, "ops@thermoforge.dev")
    t0 = datetime(2026, 12, 3, 12, 0, 0, tzinfo=timezone.utc)

    service.start_experiment_session("ops@thermoforge.dev", exp1, now_utc=t0)

    # Concurrent second experiment in same account must be blocked while active run executes
    with pytest.raises(SessionStateError):
        service.start_experiment_session("ops@thermoforge.dev", exp2, now_utc=t0 + timedelta(seconds=15))

    # Re-starting already running exp1 must fail
    with pytest.raises(SessionStateError):
        service.start_experiment_session("ops@thermoforge.dev", exp1, now_utc=t0 + timedelta(seconds=15))

    # After expiry, completion fires once and never duplicates
    first_complete = service.sync_and_complete_sessions("ops@thermoforge.dev", now_utc=t0 + timedelta(seconds=3600))
    second_complete = service.sync_and_complete_sessions("ops@thermoforge.dev", now_utc=t0 + timedelta(seconds=3605))
    assert len(first_complete) == 1
    assert first_complete[0]["experiment_id"] == exp1
    assert second_complete == []

    # Completed experiment cannot be restarted
    with pytest.raises(SessionStateError):
        service.start_experiment_session("ops@thermoforge.dev", exp1, now_utc=t0 + timedelta(seconds=3610))

    # Once furnace is clear, staged exp2 can start cleanly
    started_two = service.start_experiment_session("ops@thermoforge.dev", exp2, now_utc=t0 + timedelta(seconds=3615))
    assert started_two["status"] == "running"


def test_cross_user_smelting_session_isolation(tmp_path):
    store = SQLiteResearchStore(tmp_path / "iso.db")
    svc = SmeltingSessionService(store)
    t0 = datetime(2026, 12, 3, 14, 0, 0, tzinfo=timezone.utc)

    exp_a = _seed_configured_experiment(store, "user.a@thermoforge.dev")
    exp_b = _seed_configured_experiment(store, "user.b@thermoforge.dev")

    svc.start_experiment_session("user.a@thermoforge.dev", exp_a, now_utc=t0)

    # User B must not see User A's active session or start User A's ID
    state_b = svc.sync_user_sessions("user.b@thermoforge.dev", now_utc=t0 + timedelta(minutes=10))
    assert state_b["active_experiment"] is None
    with pytest.raises(SessionStateError):
        svc.start_experiment_session("user.b@thermoforge.dev", exp_a, now_utc=t0 + timedelta(minutes=10))

    # User B can independently ignite User B's own experiment simultaneously
    started_b = svc.start_experiment_session(
        "user.b@thermoforge.dev",
        exp_b,
        now_utc=t0 + timedelta(minutes=10),
    )
    assert started_b["status"] == "running"
    assert started_b["owner_email"] == "user.b@thermoforge.dev"


def test_supabase_session_start_and_atomic_completion_mocked(monkeypatch):
    store = SupabaseResearchStore(url="https://example.supabase.co", api_key="test-key")
    rows = {
        "BF-2026-000010": {
            "experiment_code": "BF-2026-000010",
            "owner_email": "cloud@thermoforge.dev",
            "status": "configured",
            "config_json": json.dumps(
                {
                    "entries": [
                        {"material_id": "hematite", "mass_kg": 1000.0},
                        {"material_id": "metallurgical_coke", "mass_kg": 500.0},
                        {"material_id": "limestone", "mass_kg": 300.0},
                    ],
                    "process_parameters": {
                        "hot_blast_temperature_c": 1150.0,
                        "blast_volume_nm3_per_thm": 1150.0,
                        "oxygen_enrichment_pct": 23.0,
                        "furnace_pressure_bar": 2.5,
                        "burden_distribution": "layered_bell_chute",
                    },
                }
            ),
            "process_summary_json": None,
            "duration_seconds": 3600,
            "started_at": None,
            "ends_at": None,
            "completed_at": None,
            "claimed_at": None,
            "created_at": "2026-12-03T10:00:00+00:00",
        }
    }

    def fake_get(url, headers=None, params=None, timeout=10.0):
        owner = params.get("owner_email", "").removeprefix("eq.")
        status_eq = params.get("status", "").removeprefix("eq.") if "status" in params else None
        code_eq = params.get("experiment_code", "").removeprefix("eq.") if "experiment_code" in params else None
        matched = []
        for r in rows.values():
            if r["owner_email"] != owner:
                continue
            if status_eq and r["status"] != status_eq:
                continue
            if code_eq and r["experiment_code"] != code_eq:
                continue
            matched.append(dict(r))
        return SimpleNamespace(status_code=200, text=json.dumps(matched), json=lambda: matched)

    def fake_patch(url, headers=None, params=None, json=None, timeout=10.0):
        code_eq = params.get("experiment_code", "").removeprefix("eq.")
        status_eq = params.get("status", "").removeprefix("eq.")
        rec = rows.get(code_eq)
        if rec and rec["status"] == status_eq:
            rec.update(json)
            payload = [dict(rec)]
            return SimpleNamespace(status_code=200, text="[]", json=lambda: payload)
        return SimpleNamespace(status_code=200, text="[]", json=lambda: [])

    monkeypatch.setattr("thermoforge.game.blast_furnace.store.requests.get", fake_get)
    monkeypatch.setattr("thermoforge.game.blast_furnace.store.requests.patch", fake_patch)

    svc = SmeltingSessionService(store)
    t0 = datetime(2026, 12, 3, 15, 0, 0, tzinfo=timezone.utc)
    started = svc.start_experiment_session("cloud@thermoforge.dev", "BF-2026-000010", now_utc=t0)
    assert started["status"] == "running"
    assert started["ends_at"] == "2026-12-03T16:00:00+00:00"

    # First completion after ends_at succeeds; second returns [] without duplicating
    done1 = svc.sync_and_complete_sessions("cloud@thermoforge.dev", now_utc=t0 + timedelta(seconds=3601))
    done2 = svc.sync_and_complete_sessions("cloud@thermoforge.dev", now_utc=t0 + timedelta(seconds=3610))
    assert len(done1) == 1
    assert done1[0]["status"] == "completed"
    assert done2 == []

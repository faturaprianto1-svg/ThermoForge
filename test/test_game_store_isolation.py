"""Tests for hybrid SQLite/Supabase research persistence, ID uniqueness, and user isolation."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest
import requests

from thermoforge.game.blast_furnace import (
    DEFAULT_STARTER_YARD_STOCK,
    MAX_YARD_STOCK_KG,
    BatchMaterialEntry,
    ExperimentValidationError,
    MaterialValidationError,
    ProcessParameters,
    SQLiteResearchStore,
    SupabaseResearchStore,
    build_research_store,
)


def test_sqlite_yard_stock_drafts_and_atomic_experiment_staging(tmp_path: Path):
    db_file = tmp_path / "research.db"
    store = SQLiteResearchStore(db_file)

    stock = store.get_yard_stock("Researcher@Example.com")
    assert stock["hematite"] == pytest.approx(DEFAULT_STARTER_YARD_STOCK["hematite"])

    updated = store.collect_material("researcher@example.com", "hematite", 350.0)
    assert updated["hematite"] == pytest.approx(DEFAULT_STARTER_YARD_STOCK["hematite"] + 350.0)

    with pytest.raises(MaterialValidationError):
        store.collect_material("researcher@example.com", "hematite", MAX_YARD_STOCK_KG)

    store.save_charging_draft(
        "researcher@example.com",
        [{"material_id": "hematite", "mass_kg": 400.0}],
        ProcessParameters(hot_blast_temperature_c=1180.0).to_dict(),
    )
    draft = store.get_charging_draft("researcher@example.com")
    assert draft["entries"][0]["mass_kg"] == 400.0
    assert draft["process_parameters"]["hot_blast_temperature_c"] == 1180.0

    # Create 2 experiments across sequential monotonic IDs with atomic Yard deduction
    t0 = datetime(2026, 12, 3, 10, 0, tzinfo=timezone.utc)
    exp1 = store.create_experiment_configuration(
        "researcher@example.com",
        entries=[
            BatchMaterialEntry("hematite", 500.0),
            BatchMaterialEntry("metallurgical_coke", 200.0),
            BatchMaterialEntry("limestone", 100.0),
        ],
        process_parameters=ProcessParameters(),
        now_utc=t0,
    )
    exp2 = store.create_experiment_configuration(
        "researcher@example.com",
        entries=[
            BatchMaterialEntry("magnetite", 400.0),
            BatchMaterialEntry("metallurgical_coke", 180.0),
        ],
        process_parameters=ProcessParameters(),
        now_utc=t0,
    )
    assert exp1.experiment_id == "BF-2026-000001"
    assert exp2.experiment_id == "BF-2026-000002"
    assert exp1.experiment_id != exp2.experiment_id

    after_stock = store.get_yard_stock("researcher@example.com")
    assert after_stock["hematite"] == pytest.approx(DEFAULT_STARTER_YARD_STOCK["hematite"] + 350.0 - 500.0)
    assert after_stock["metallurgical_coke"] == pytest.approx(
        DEFAULT_STARTER_YARD_STOCK["metallurgical_coke"] - 380.0
    )

    # Failed batch exceeds Yard Stock -> zero partial deduction
    with pytest.raises(ExperimentValidationError):
        store.create_experiment_configuration(
            "researcher@example.com",
            entries=[
                BatchMaterialEntry("hematite", 40_000.0),
                BatchMaterialEntry("metallurgical_coke", 200.0),
            ],
            process_parameters=ProcessParameters(),
        )
    assert store.get_yard_stock("researcher@example.com")["metallurgical_coke"] == pytest.approx(
        after_stock["metallurgical_coke"]
    )


def test_user_isolation_across_stock_drafts_and_experiments(tmp_path: Path):
    store = SQLiteResearchStore(tmp_path / "isolation.db")
    exp_a = store.create_experiment_configuration(
        "alice@thermoforge.dev",
        entries=[
            BatchMaterialEntry("hematite", 450.0),
            BatchMaterialEntry("metallurgical_coke", 180.0),
        ],
        process_parameters=ProcessParameters(),
    )
    store.save_charging_draft(
        "alice@thermoforge.dev",
        [{"material_id": "hematite", "mass_kg": 123.0}],
        ProcessParameters().to_dict(),
    )

    # Bob has clean independent yard stock, draft, and experiment list
    assert store.get_yard_stock("bob@thermoforge.dev")["hematite"] == pytest.approx(
        DEFAULT_STARTER_YARD_STOCK["hematite"]
    )
    assert store.get_charging_draft("bob@thermoforge.dev")["entries"] == []
    assert store.list_experiments("bob@thermoforge.dev") == []
    assert store.get_experiment("bob@thermoforge.dev", exp_a.experiment_id) is None
    assert store.get_experiment("alice@thermoforge.dev", exp_a.experiment_id) is not None


def test_supabase_store_and_builder_selection(monkeypatch, tmp_path: Path):
    calls: list[tuple[str, str, dict | None]] = []

    def fake_get(url, headers=None, params=None, timeout=10):
        calls.append(("GET", url, params))
        if url.endswith("/bf_material_stock"):
            return SimpleNamespace(
                status_code=200,
                json=lambda: [{"material_id": "hematite", "quantity_kg": 1500.0}],
                text="[]",
            )
        if url.endswith("/bf_experiments"):
            if "experiment_code" in (params or {}) and str(params["experiment_code"]).startswith("eq."):
                return SimpleNamespace(status_code=200, json=lambda: [], text="[]")
            return SimpleNamespace(
                status_code=200,
                json=lambda: [{"experiment_code": "BF-2026-000004"}],
                text="[]",
            )
        return SimpleNamespace(status_code=200, json=lambda: [], text="[]")

    def fake_post(url, headers=None, params=None, json=None, timeout=10):
        calls.append(("POST", url, params))
        return SimpleNamespace(status_code=201, json=lambda: [json], text="[{}]")

    def fake_patch(url, headers=None, params=None, json=None, timeout=10):
        calls.append(("PATCH", url, params))
        return SimpleNamespace(status_code=200, json=lambda: [json], text="[{}]")

    monkeypatch.setattr(requests, "get", fake_get)
    monkeypatch.setattr(requests, "post", fake_post)
    monkeypatch.setattr(requests, "patch", fake_patch)

    store = build_research_store(
        secrets={"supabase": {"url": "https://demo.supabase.co", "service_role_key": "sb-secret"}}
    )
    assert isinstance(store, SupabaseResearchStore)
    assert store.backend_name == "supabase"

    cfg = store.create_experiment_configuration(
        "user@cloud.dev",
        entries=[
            BatchMaterialEntry("hematite", 300.0),
            BatchMaterialEntry("metallurgical_coke", 120.0),
        ],
        process_parameters=ProcessParameters(),
        deduct_yard_stock=False,
        now_utc=datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc),
    )
    assert cfg.experiment_id == "BF-2026-000005"
    assert any((p or {}).get("owner_email") == "eq.user@cloud.dev" for m, _, p in calls if m == "GET")

    local_store = build_research_store(secrets={}, db_path=tmp_path / "local.db")
    assert isinstance(local_store, SQLiteResearchStore)

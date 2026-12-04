"""Automated tests for Phase 2 raw material catalog, charge validation, and recipes."""

from __future__ import annotations

import math

import pytest

from thermoforge.game.blast_furnace import (
    EXPERIMENT_ID_RE,
    MAX_BATCH_MATERIAL_KG,
    RAW_MATERIALS_BY_ID,
    RAW_MATERIAL_CATALOG,
    BatchMaterialEntry,
    ExperimentValidationError,
    MaterialValidationError,
    ProcessParameters,
    build_experiment_configuration,
    evaluate_charge_configuration,
    format_experiment_id,
    get_material_spec,
    list_materials_by_category,
    validate_material_quantity,
)


def test_catalog_contains_twelve_documented_materials_without_fabricated_fields():
    assert len(RAW_MATERIAL_CATALOG) == 12
    assert len(list_materials_by_category("iron_bearing")) == 6
    assert len(list_materials_by_category("reducing_agent")) == 4
    assert len(list_materials_by_category("flux")) == 2

    # Stoichiometric pure oxide Fe grades from IUPAC atomic weights
    hematite = get_material_spec("hematite")
    magnetite = get_material_spec("magnetite")
    goethite = get_material_spec("goethite")
    assert hematite.iron_content_pct == pytest.approx(69.94, abs=0.05)
    assert magnetite.iron_content_pct == pytest.approx(72.36, abs=0.05)
    assert goethite.iron_content_pct == pytest.approx(62.85, abs=0.05)
    assert hematite.purity_pct is None
    assert hematite.moisture_content_pct is None

    # Commercial/natural variable materials must explicitly report Unspecified (None), never invented
    for var_id in (
        "limonite",
        "iron_ore_sinter",
        "iron_ore_pellets",
        "metallurgical_coke",
        "coal",
        "charcoal",
        "pci_coal",
        "dolomite",
    ):
        spec = RAW_MATERIALS_BY_ID[var_id]
        assert spec.chemical_composition is None
        assert spec.iron_content_pct is None
        assert spec.purity_pct is None
        assert spec.moisture_content_pct is None
        assert "Unspecified" in spec.provenance


def test_material_quantity_validation_boundaries_and_invalid_inputs():
    assert validate_material_quantity("hematite", 0.0, allow_zero=True) == 0.0
    assert validate_material_quantity("hematite", MAX_BATCH_MATERIAL_KG) == MAX_BATCH_MATERIAL_KG

    with pytest.raises(MaterialValidationError):
        validate_material_quantity("hematite", 0.0, allow_zero=False)
    for bad in (-1.0, float("nan"), float("inf"), MAX_BATCH_MATERIAL_KG + 1.0, True):
        with pytest.raises(MaterialValidationError):
            validate_material_quantity("hematite", bad)
    with pytest.raises(MaterialValidationError):
        validate_material_quantity("unobtainium", 100.0)


def test_charge_evaluation_proportions_ratios_and_warnings():
    res = evaluate_charge_configuration(
        [
            {"material_id": "hematite", "mass_kg": 1000.0},
            {"material_id": "metallurgical_coke", "mass_kg": 400.0},
            {"material_id": "limestone", "mass_kg": 200.0},
        ],
        available_stock={"hematite": 1500.0, "metallurgical_coke": 500.0, "limestone": 300.0},
    )
    assert res["is_valid"] is True
    assert res["total_mass_kg"] == pytest.approx(1600.0)
    assert res["category_shares_pct"]["iron_bearing"] == pytest.approx(62.5)
    assert res["category_shares_pct"]["reducing_agent"] == pytest.approx(25.0)
    assert res["category_shares_pct"]["flux"] == pytest.approx(12.5)
    assert res["reducing_to_ore_ratio"] == pytest.approx(0.4)
    assert res["known_stoich_fe_kg"] == pytest.approx(699.4, abs=0.5)

    # Stock shortfall error & missing reductant error
    bad_stock = evaluate_charge_configuration(
        [{"material_id": "hematite", "mass_kg": 500.0}],
        available_stock={"hematite": 100.0},
    )
    assert bad_stock["is_valid"] is False
    assert any("Insufficient Yard Stock" in err for err in bad_stock["errors"])
    assert any("reducing agent" in err for err in bad_stock["errors"])

    # Missing flux triggers non-fatal warning while remaining valid
    no_flux = evaluate_charge_configuration(
        [
            BatchMaterialEntry("hematite", 1000.0),
            BatchMaterialEntry("metallurgical_coke", 100.0),
        ]
    )
    assert no_flux["is_valid"] is True
    assert no_flux["validation_status"] == "valid_with_warnings"
    assert any("flux" in w.lower() for w in no_flux["warnings"])
    assert any("Low reducing-agent-to-ore" in w for w in no_flux["warnings"])


def test_experiment_id_format_and_process_parameter_bounds():
    exp_id = format_experiment_id(2026, 1)
    assert exp_id == "BF-2026-000001"
    assert EXPERIMENT_ID_RE.match(exp_id)

    with pytest.raises(ValueError):
        format_experiment_id(2026, 0)

    params = ProcessParameters(hot_blast_temperature_c=750.0, oxygen_enrichment_pct=32.0)
    cfg = build_experiment_configuration(
        experiment_id="BF-2026-000007",
        owner_email="Engineer@Test.com",
        entries=[
            BatchMaterialEntry("hematite", 500.0),
            BatchMaterialEntry("metallurgical_coke", 220.0),
        ],
        process_parameters=params,
    )
    assert cfg.owner_email == "engineer@test.com"
    assert cfg.process_parameters.hot_blast_temperature_c == 750.0
    assert any("Low hot blast temperature" in w for w in cfg.warnings)
    assert any("High oxygen enrichment" in w for w in cfg.warnings)

    bad_params = ProcessParameters(hot_blast_temperature_c=200.0)
    with pytest.raises(ExperimentValidationError):
        bad_params.validate()

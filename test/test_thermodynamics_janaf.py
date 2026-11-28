"""Automated tests for NIST-JANAF data provenance, stoichiometry, reaction thermodynamics, and BF scenario model."""

import math
import pytest

from thermoforge.equipment import BlastFurnace, EquipmentRegistry
from thermoforge.simulation import (
    EquipmentSimulationRegistry,
    SimulationExecutor,
    SimulationRegistry,
)
from thermoforge.simulation.models import BlastFurnaceReductionEquilibriumModel
from thermoforge.thermodynamics import (
    BlastFurnaceOperatingScenario,
    MissingThermodynamicDataError,
    REACTIONS,
    StoichiometryError,
    ThermodynamicRangeError,
    compute_baur_glassner_curves,
    evaluate_operating_scenario,
    evaluate_reaction,
    get_default_database,
    get_reaction_availability,
    molar_mass_g_per_mol,
    parse_formula,
    validate_reaction_balance,
)


def test_formula_parser_handles_fractional_wustite():
    parsed = parse_formula("Fe0.947O")
    assert parsed["Fe"] == pytest.approx(0.947)
    assert parsed["O"] == pytest.approx(1.0)
    assert molar_mass_g_per_mol("Fe2O3") == pytest.approx(159.687, rel=1e-4)


def test_stoichiometry_conservation_detects_unbalanced_reaction():
    ok = validate_reaction_balance({"Fe2O3": 3, "CO": 1}, {"Fe3O4": 2, "CO2": 1})
    assert ok.is_balanced is True

    bad = validate_reaction_balance({"Fe2O3": 1, "CO": 1}, {"Fe": 2, "CO2": 1})
    assert bad.is_balanced is False
    assert "O" in bad.imbalances

    with pytest.raises(StoichiometryError):
        parse_formula("Invalid123$$")


def test_janaf_provenance_and_phase_segments_loaded():
    db = get_default_database()
    prov = db.dataset_provenance()
    assert prov["table_count"] == 16
    assert "10.18434/T42S31" in prov["doi"]

    fe_ref = db.get("Fe(ref)")
    assert fe_ref.valid_min_k == pytest.approx(298.15)
    assert len(fe_ref.segments) >= 4  # alpha, gamma, delta, liquid

    # Verify solid FeO(cr) strictly stops at 1650 K melting transition
    feo_cr = db.get("FeO(cr)")
    assert feo_cr.valid_max_k == pytest.approx(1650.0)
    with pytest.raises(ThermodynamicRangeError):
        feo_cr.evaluate_at(1700.0)

    # Verify liquid FeO(l) strictly requires >= 1650 K
    feo_liq = db.get("FeO(l)")
    assert feo_liq.valid_min_k == pytest.approx(1650.0)
    with pytest.raises(ThermodynamicRangeError):
        feo_liq.evaluate_at(1500.0)


def test_boudouard_reference_values_against_janaf_tables():
    # Exact table point T = 1200 K for C(ref) + CO2(g) -> 2CO(g):
    # CO(g): dH_298=-110.527, H_rel=28.430, S=240.679
    # CO2(g): dH_298=-393.522, H_rel=44.473, S=279.307
    # C(ref): dH_298=0, H_rel=16.003, S=28.409
    res = evaluate_reaction("boudouard", 1200.0)
    assert res.interpolated is False
    assert res.delta_r_h_kj_mol == pytest.approx(168.615, abs=0.05)
    assert res.delta_r_s_j_mol_k == pytest.approx(173.462, abs=0.05)
    assert res.delta_r_g_std_kj_mol == pytest.approx(-39.539, abs=0.05)
    assert res.ln_k > 0


def test_interpolation_strictly_within_valid_phase_bounds():
    res = evaluate_reaction("hematite_to_magnetite", 850.0)
    assert res.interpolated is True
    assert res.delta_r_g_std_kj_mol < 0

    with pytest.raises(ThermodynamicRangeError):
        evaluate_reaction("hematite_to_magnetite", 2700.0)


def test_missing_casio3_is_explicitly_blocked_not_fabricated():
    avail = get_reaction_availability("slag_calcium_silicate")
    assert avail["available"] is False
    assert "CaSiO3(cr)" in avail["missing_species"]

    with pytest.raises(MissingThermodynamicDataError):
        evaluate_reaction("slag_calcium_silicate", 1500.0)


def test_non_standard_reaction_gibbs_with_reaction_quotient():
    # At 1200 K, FeO + CO -> Fe + CO2 has ΔG° > 0 (+16 kJ/mol),
    # so high CO/CO2 ratio is required to drive ΔG < 0.
    lean_co = evaluate_reaction(
        "wustite_stoich_to_iron",
        1200.0,
        gas_partial_pressures_bar={"CO": 0.2, "CO2": 0.4},
    )
    rich_co = evaluate_reaction(
        "wustite_stoich_to_iron",
        1200.0,
        gas_partial_pressures_bar={"CO": 0.45, "CO2": 0.05},
    )
    assert lean_co.delta_r_g_actual_kj_mol > 0
    assert rich_co.delta_r_g_actual_kj_mol < lean_co.delta_r_g_actual_kj_mol


def test_baur_glassner_curves_physical_monotonicity():
    curves = compute_baur_glassner_curves(t_min_k=800.0, t_max_k=1400.0, n_points=7)
    assert len(curves["temperature_k"]) == 7
    # Boudouard CO% increases strongly with temperature
    assert curves["boudouard_co_pct"][-1] > curves["boudouard_co_pct"][0]


def test_operating_scenario_validation_and_integration():
    scenario = BlastFurnaceOperatingScenario()
    out = evaluate_operating_scenario(scenario)
    assert out["calculated"]["blast_moles_per_thm"] > 40000
    assert out["calculated"]["blast_preheat_mj_per_thm"] > 1000
    assert "wustite_nonstoich_to_iron" in out["zone_reactions"]

    bad = BlastFurnaceOperatingScenario(blast_temperature_c=50.0)
    with pytest.raises(ValueError):
        bad.validate()


def test_equipment_simulation_executor_integration():
    eq_reg = EquipmentRegistry()
    eq_reg.register(BlastFurnace())
    sim_reg = SimulationRegistry()
    sim_reg.register(BlastFurnaceReductionEquilibriumModel())
    mapping = EquipmentSimulationRegistry(eq_reg, sim_reg)
    mapping.assign("blast_furnace", "blast_furnace_reduction_equilibrium")

    executor = SimulationExecutor(mapping)
    result = executor.execute(
        "blast_furnace",
        "blast_furnace_reduction_equilibrium",
        {"t_min_k": 800.0, "t_max_k": 1400.0, "n_points": 13},
    )
    assert len(result.outputs["temperature_k"]) == 13
    assert result.units["boudouard_co_pct"] == "% CO/(CO+CO2)"


def test_studio_page_executor_wiring():
    from app.studios.blast_furnace_studio_page import _get_blast_furnace_executor

    furnace, executor = _get_blast_furnace_executor()
    assert furnace.metadata.id == "blast_furnace"
    res = executor.execute(
        "blast_furnace",
        "blast_furnace_reduction_equilibrium",
        {"t_min_k": 800.0, "t_max_k": 1200.0, "n_points": 5},
    )
    assert len(res.outputs["temperature_k"]) == 5


def test_janaf_curve_and_boiling_continuity_bounds():
    from thermoforge.thermodynamics.reactions import evaluate_reaction_curve

    avail = get_reaction_availability("wustite_nonstoich_to_iron")
    assert avail["available"] is True
    curve = evaluate_reaction_curve(
        "wustite_nonstoich_to_iron",
        avail["valid_min_k"],
        avail["valid_max_k"],
        n_points=45,
    )
    assert len(curve) == 45

    fe_liq = get_default_database().get("Fe(l)")
    pt = fe_liq.evaluate_at(3115.0)
    assert pt["interpolated"] is True
    assert 3100.0 <= fe_liq.valid_max_k <= 3133.4

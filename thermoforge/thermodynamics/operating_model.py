"""Transparent operating scenario & mass/energy estimate model for Blast Furnace Studio."""

from dataclasses import dataclass
from typing import Any

from thermoforge.calculators.ideal_gas import calculate_amount
from thermoforge.calculators.sensible_heat import calculate_sensible_heat
from thermoforge.core.units import convert
from thermoforge.thermodynamics.reactions import evaluate_reaction
from thermoforge.thermodynamics.stoichiometry import ATOMIC_WEIGHTS_G_MOL, molar_mass_g_per_mol

# Approximate constant air cp near blast conditions (explicitly labeled as scenario assumption)
ASSUMED_AIR_CP_J_KG_K = 1090.0
ASSUMED_AIR_DENSITY_STP_KG_M3 = 1.292


@dataclass(frozen=True)
class BlastFurnaceOperatingScenario:
    """User-controlled scenario inputs with strict provenance classification."""

    blast_temperature_c: float = 1150.0
    top_pressure_bar_abs: float = 2.5
    blast_oxygen_fraction: float = 0.23
    coke_rate_kg_per_thm: float = 460.0
    hot_blast_volume_nm3_per_thm: float = 1150.0
    zone_temperature_k: float = 1200.0
    gas_co_fraction_of_co_co2: float = 0.72

    def validate(self) -> None:
        if not (600.0 <= self.blast_temperature_c <= 1400.0):
            raise ValueError("Blast temperature must be between 600 °C and 1400 °C.")
        if not (1.0 <= self.top_pressure_bar_abs <= 5.0):
            raise ValueError("Top pressure must be between 1.0 and 5.0 bar(abs).")
        if not (0.20 <= self.blast_oxygen_fraction <= 0.35):
            raise ValueError("Blast oxygen mole fraction must be between 0.20 and 0.35.")
        if not (280.0 <= self.coke_rate_kg_per_thm <= 700.0):
            raise ValueError("Coke rate must be between 280 and 700 kg/tHM.")
        if not (800.0 <= self.hot_blast_volume_nm3_per_thm <= 1600.0):
            raise ValueError("Hot blast volume must be between 800 and 1600 Nm³/tHM.")
        if not (600.0 <= self.zone_temperature_k <= 1650.0):
            raise ValueError("Selected reduction zone temperature must be between 600 K and 1650 K.")
        if not (0.05 <= self.gas_co_fraction_of_co_co2 <= 0.98):
            raise ValueError("CO/(CO+CO2) gas fraction must be between 0.05 and 0.98.")


def evaluate_operating_scenario(scenario: BlastFurnaceOperatingScenario) -> dict[str, Any]:
    """Compute transparent thermodynamic & stoichiometric metrics for a blast furnace scenario."""
    scenario.validate()

    t_blast_k = convert(scenario.blast_temperature_c, "degC", "K")
    p_stp_pa = 101325.0
    t_stp_k = 273.15

    # Ideal gas molar flow of hot blast (explicitly uses thermoforge.calculators.ideal_gas)
    blast_moles_per_thm = calculate_amount(
        pressure_pa=p_stp_pa,
        volume_m3=scenario.hot_blast_volume_nm3_per_thm,
        temperature_k=t_stp_k,
    )
    o2_moles_per_thm = blast_moles_per_thm * scenario.blast_oxygen_fraction

    # Hot blast sensible preheat enthalpy relative to 25 °C (uses thermoforge.calculators.sensible_heat)
    blast_mass_kg_per_thm = scenario.hot_blast_volume_nm3_per_thm * ASSUMED_AIR_DENSITY_STP_KG_M3
    blast_preheat_mj_per_thm = (
        calculate_sensible_heat(
            mass_kg=blast_mass_kg_per_thm,
            specific_heat_j_kg_k=ASSUMED_AIR_CP_J_KG_K,
            initial_temperature_k=298.15,
            final_temperature_k=t_blast_k,
        )
        / 1e6
    )

    # Stoichiometric theoretical reference for reducing pure Fe2O3 to 1000 kg Fe (1 tHM basis)
    # 1000 kg Fe = 17,906.7 mol Fe -> requires 1.5 * n_Fe mol O removed = 26,860 mol O
    moles_fe_per_tonne = (1000.0 * 1000.0) / ATOMIC_WEIGHTS_G_MOL["Fe"]
    moles_fe2o3_per_tonne = moles_fe_per_tonne / 2.0
    theoretical_fe2o3_kg_per_tonne = (moles_fe2o3_per_tonne * molar_mass_g_per_mol("Fe2O3")) / 1000.0

    # If all O goes to CO: Fe2O3 + 3C -> 2Fe + 3CO (3 mol C / 2 mol Fe)
    stoich_carbon_co_only_kg = (
        1.5 * moles_fe_per_tonne * ATOMIC_WEIGHTS_G_MOL["C"]
    ) / 1000.0
    # Assumed 88% fixed carbon in coke (clearly tagged as assumed)
    assumed_coke_carbon_fraction = 0.88
    input_carbon_kg_per_thm = scenario.coke_rate_kg_per_thm * assumed_coke_carbon_fraction

    # Non-standard reaction driving forces at scenario gas composition & zone temperature
    # Assume CO + CO2 partial pressure sum ≈ 0.42 * P_top (typical N2-diluted bosh/stack gas assumption)
    assumed_c_gas_sum_bar = 0.42 * scenario.top_pressure_bar_abs
    p_co_bar = assumed_c_gas_sum_bar * scenario.gas_co_fraction_of_co_co2
    p_co2_bar = assumed_c_gas_sum_bar * (1.0 - scenario.gas_co_fraction_of_co_co2)
    gas_pressures = {"CO": p_co_bar, "CO2": p_co2_bar}

    zone_reactions = {
        rxn_id: evaluate_reaction(
            rxn_id,
            scenario.zone_temperature_k,
            gas_partial_pressures_bar=gas_pressures,
        )
        for rxn_id in (
            "hematite_to_magnetite",
            "magnetite_to_wustite",
            "wustite_nonstoich_to_iron",
            "boudouard",
        )
    }

    return {
        "inputs": {
            "blast_temperature_c": scenario.blast_temperature_c,
            "blast_temperature_k": t_blast_k,
            "top_pressure_bar_abs": scenario.top_pressure_bar_abs,
            "blast_oxygen_fraction": scenario.blast_oxygen_fraction,
            "coke_rate_kg_per_thm": scenario.coke_rate_kg_per_thm,
            "hot_blast_volume_nm3_per_thm": scenario.hot_blast_volume_nm3_per_thm,
            "zone_temperature_k": scenario.zone_temperature_k,
            "gas_co_fraction_of_co_co2": scenario.gas_co_fraction_of_co_co2,
        },
        "calculated": {
            "blast_moles_per_thm": blast_moles_per_thm,
            "o2_moles_per_thm": o2_moles_per_thm,
            "blast_preheat_mj_per_thm": blast_preheat_mj_per_thm,
            "theoretical_pure_fe2o3_kg_per_t_fe": theoretical_fe2o3_kg_per_tonne,
            "stoich_carbon_direct_co_kg_per_t_fe": stoich_carbon_co_only_kg,
            "input_fixed_carbon_kg_per_thm": input_carbon_kg_per_thm,
            "assumed_p_co_bar": p_co_bar,
            "assumed_p_co2_bar": p_co2_bar,
        },
        "zone_reactions": zone_reactions,
        "provenance_tags": {
            "blast_moles_per_thm": "CALCULATED (Ideal Gas PV = nRT, Z = 1)",
            "blast_preheat_mj_per_thm": "CALCULATED (Sensible Heat, assumed constant air cp = 1090 J/kg·K)",
            "theoretical_pure_fe2o3_kg_per_t_fe": "CALCULATED (Stoichiometric Fe mass balance, pure Fe2O3)",
            "input_fixed_carbon_kg_per_thm": "ESTIMATED (User coke rate × assumed 88% fixed C)",
            "zone_reactions": "CALCULATED (NIST-JANAF SRD 13 + assumed p_CO+p_CO2 = 42% of top pressure)",
        },
    }

"""Steady-state Blast Furnace Mass Balance & First-Law Enthalpy Balance (TF-M07).

Computes closed elemental mass conservation (Fe, Si, Ca, Al, C, O, N, H) and
298.15 K standard reference heat input/output accounting normalized per
1000 kg (1 tonne) of hot metal (tHM).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from thermoforge.thermodynamics.stoichiometry import ATOMIC_WEIGHTS_G_MOL, molar_mass_g_per_mol

# Explicit thermodynamic & thermochemical reference constants (298.15 K basis)
DH_C_TO_CO_KJ_MOL = 110.525       # C(s) + 0.5 O2 -> CO(g), exothermic (+ heat release)
DH_CO_TO_CO2_KJ_MOL = 282.984     # CO(g) + 0.5 O2 -> CO2(g), exothermic (+ heat release)
DH_FE2O3_DECOMP_KJ_MOL = 824.2    # Fe2O3(s) -> 2 Fe(s) + 1.5 O2(g), endothermic demand
DH_SIO2_DECOMP_KJ_MOL = 910.7     # SiO2(s) -> Si(s) + O2(g), endothermic demand
DH_CACO3_CALC_KJ_MOL = 178.3      # CaCO3(s) -> CaO(s) + CO2(g), endothermic demand

WATER_VAP_LATENT_298_KJ_KG = 2442.0  # Water vaporization at 298.15 K
HM_SPECIFIC_HEAT_KJ_KG_K = 0.76      # Effective solid-liquid mean cp for iron/carbon melt
HM_LATENT_HEAT_KJ_KG = 247.0         # Melting enthalpy contribution of pig iron
SLAG_SPECIFIC_HEAT_KJ_KG_K = 1.15    # Liquid calcium-alumino-silicate slag mean cp
SLAG_LATENT_HEAT_KJ_KG = 210.0       # Fusion enthalpy contribution of slag
SLAG_FORMATION_EXO_KJ_KG_CAO = 1600.0  # Exothermic silicate formation per kg CaO flux

AL2O3_GANGUE_SHARE = 0.28            # Assumed Al2O3 share of acidic ore/ash gangue
SIO2_GANGUE_SHARE = 0.72             # Assumed SiO2 share of acidic ore/ash gangue
ASH_SIO2_SHARE = 0.65                # Assumed SiO2 share of coke/PCI mineral ash
ASH_AL2O3_SHARE = 0.35               # Assumed Al2O3 share of coke/PCI mineral ash

M_AL2O3_G_MOL = 101.961
M_SIO2_G_MOL = molar_mass_g_per_mol("SiO2")
M_FE2O3_G_MOL = molar_mass_g_per_mol("Fe2O3")
M_CAO_G_MOL = molar_mass_g_per_mol("CaO")
M_CACO3_G_MOL = molar_mass_g_per_mol("CaCO3")
M_CO_G_MOL = molar_mass_g_per_mol("CO")
M_CO2_G_MOL = molar_mass_g_per_mol("CO2")
M_H2O_G_MOL = molar_mass_g_per_mol("H2O")
M_O2_G_MOL = molar_mass_g_per_mol("O2")
M_N2_G_MOL = molar_mass_g_per_mol("N2")


class FurnaceBalanceError(ValueError):
    """Raised when blast furnace mass/energy inputs violate physical or stoichiometric bounds."""


@dataclass(frozen=True)
class BlastFurnaceBalanceInput:
    """User-configurable mass & thermal balance inputs per 1,000 kg hot metal (1 tHM)."""

    hot_metal_carbon_pct: float = 4.3
    hot_metal_silicon_pct: float = 0.7
    ore_fe2o3_pct: float = 86.0
    coke_rate_kg_thm: float = 440.0
    coke_fixed_carbon_pct: float = 87.5
    coke_ash_pct: float = 10.5
    coke_moisture_pct: float = 2.0
    pci_rate_kg_thm: float = 120.0
    pci_carbon_pct: float = 78.0
    pci_ash_pct: float = 10.0
    pci_oxygen_pct: float = 7.5
    pci_moisture_pct: float = 4.5
    target_slag_basicity_b2: float = 1.15
    top_gas_co_utilization_pct: float = 48.0
    blast_temperature_c: float = 1150.0
    blast_oxygen_pct: float = 23.0
    hot_metal_temp_c: float = 1480.0
    slag_temp_c: float = 1520.0
    top_gas_temp_c: float = 180.0

    def validate(self) -> None:
        if not (2.5 <= self.hot_metal_carbon_pct <= 5.5):
            raise FurnaceBalanceError("Hot metal carbon content must be between 2.5% and 5.5%.")
        if not (0.1 <= self.hot_metal_silicon_pct <= 2.5):
            raise FurnaceBalanceError("Hot metal silicon content must be between 0.1% and 2.5%.")
        if self.hot_metal_carbon_pct + self.hot_metal_silicon_pct >= 10.0:
            raise FurnaceBalanceError("Combined hot metal C + Si cannot reach or exceed 10%.")
        if not (70.0 <= self.ore_fe2o3_pct <= 98.0):
            raise FurnaceBalanceError("Iron ore Fe2O3 grade must be between 70% and 98%.")
        if not (220.0 <= self.coke_rate_kg_thm <= 750.0):
            raise FurnaceBalanceError("Coke rate must be between 220 and 750 kg/tHM.")
        coke_sum = self.coke_fixed_carbon_pct + self.coke_ash_pct + self.coke_moisture_pct
        if abs(coke_sum - 100.0) > 1e-3:
            raise FurnaceBalanceError("Coke composition (Fixed C + Ash + Moisture) must sum to 100%.")
        if not (0.0 <= self.pci_rate_kg_thm <= 260.0):
            raise FurnaceBalanceError("PCI rate must be between 0 and 260 kg/tHM.")
        pci_sum = self.pci_carbon_pct + self.pci_ash_pct + self.pci_oxygen_pct + self.pci_moisture_pct
        if abs(pci_sum - 100.0) > 1e-3:
            raise FurnaceBalanceError("PCI composition (C + Ash + O + Moisture) must sum to 100%.")
        if not (0.7 <= self.target_slag_basicity_b2 <= 1.6):
            raise FurnaceBalanceError("Target slag basicity (CaO/SiO2) must be between 0.70 and 1.60.")
        if not (25.0 <= self.top_gas_co_utilization_pct <= 65.0):
            raise FurnaceBalanceError("Top-gas CO utilization must be between 25% and 65%.")
        if not (600.0 <= self.blast_temperature_c <= 1400.0):
            raise FurnaceBalanceError("Hot blast temperature must be between 600 °C and 1400 °C.")
        if not (20.5 <= self.blast_oxygen_pct <= 36.0):
            raise FurnaceBalanceError("Blast oxygen concentration must be between 20.5% and 36.0%.")
        if not (1300.0 <= self.hot_metal_temp_c <= 1650.0):
            raise FurnaceBalanceError("Hot metal tapping temperature must be between 1300 °C and 1650 °C.")
        if not (1350.0 <= self.slag_temp_c <= 1700.0):
            raise FurnaceBalanceError("Slag tapping temperature must be between 1350 °C and 1700 °C.")
        if not (80.0 <= self.top_gas_temp_c <= 400.0):
            raise FurnaceBalanceError("Top gas off-take temperature must be between 80 °C and 400 °C.")


@dataclass(frozen=True)
class BlastFurnaceBalanceResult:
    """Closed mass and First-Law energy balance output per 1,000 kg hot metal."""

    mass_in_kg: dict[str, float]
    mass_out_kg: dict[str, float]
    total_mass_in_kg: float
    total_mass_out_kg: float
    mass_closure_diff_kg: float
    blast_volume_nm3_thm: float
    top_gas_volume_nm3_thm: float
    top_gas_co_vol_pct: float
    top_gas_co2_vol_pct: float
    top_gas_n2_vol_pct: float
    slag_rate_kg_thm: float
    limestone_rate_kg_thm: float
    iron_ore_rate_kg_thm: float
    heat_input_mj: dict[str, float]
    heat_output_mj: dict[str, float]
    total_heat_input_mj: float
    total_accounted_process_heat_mj: float
    wall_and_cooling_loss_mj: float
    total_heat_output_mj: float
    thermal_efficiency_pct: float
    worked_steps: list[dict[str, str]]
    assumptions: tuple[str, ...]


def compute_blast_furnace_balance(
    params: BlastFurnaceBalanceInput,
) -> BlastFurnaceBalanceResult:
    """Solve coupled steady-state mass balance and 298.15 K heat balance for 1 tHM."""
    params.validate()

    # 1. Hot Metal Composition (1,000 kg basis: Fe + C + Si closed exact)
    hm_c_kg = 1000.0 * (params.hot_metal_carbon_pct / 100.0)
    hm_si_kg = 1000.0 * (params.hot_metal_silicon_pct / 100.0)
    hm_fe_kg = 1000.0 - hm_c_kg - hm_si_kg

    n_fe_mol = (hm_fe_kg * 1000.0) / ATOMIC_WEIGHTS_G_MOL["Fe"]
    n_fe2o3_mol = n_fe_mol / 2.0
    m_fe2o3_kg = (n_fe2o3_mol * M_FE2O3_G_MOL) / 1000.0

    m_ore_kg = m_fe2o3_kg / (params.ore_fe2o3_pct / 100.0)
    m_ore_gangue_kg = m_ore_kg - m_fe2o3_kg
    m_ore_sio2_kg = m_ore_gangue_kg * SIO2_GANGUE_SHARE
    m_ore_al2o3_kg = m_ore_gangue_kg * AL2O3_GANGUE_SHARE

    # 2. Coke & PCI Breakdown
    m_coke_kg = params.coke_rate_kg_thm
    m_coke_c_kg = m_coke_kg * (params.coke_fixed_carbon_pct / 100.0)
    m_coke_ash_kg = m_coke_kg * (params.coke_ash_pct / 100.0)
    m_coke_h2o_kg = m_coke_kg * (params.coke_moisture_pct / 100.0)

    m_pci_kg = params.pci_rate_kg_thm
    m_pci_c_kg = m_pci_kg * (params.pci_carbon_pct / 100.0)
    m_pci_ash_kg = m_pci_kg * (params.pci_ash_pct / 100.0)
    m_pci_o_kg = m_pci_kg * (params.pci_oxygen_pct / 100.0)
    m_pci_h2o_kg = m_pci_kg * (params.pci_moisture_pct / 100.0)

    # 3. Slag & Flux (CaCO3 calcination to satisfy target B2 = CaO / SiO2_slag)
    n_si_reduced_mol = (hm_si_kg * 1000.0) / ATOMIC_WEIGHTS_G_MOL["Si"]
    m_sio2_reduced_kg = (n_si_reduced_mol * M_SIO2_G_MOL) / 1000.0
    m_sio2_total_in_kg = m_ore_sio2_kg + (m_coke_ash_kg + m_pci_ash_kg) * ASH_SIO2_SHARE
    m_sio2_slag_kg = m_sio2_total_in_kg - m_sio2_reduced_kg
    if m_sio2_slag_kg <= 0.0:
        raise FurnaceBalanceError(
            "Total burden SiO2 is insufficient to supply the requested hot metal silicon reduction."
        )
    m_al2o3_slag_kg = m_ore_al2o3_kg + (m_coke_ash_kg + m_pci_ash_kg) * ASH_AL2O3_SHARE

    m_cao_req_kg = params.target_slag_basicity_b2 * m_sio2_slag_kg
    n_cao_mol = (m_cao_req_kg * 1000.0) / M_CAO_G_MOL
    m_limestone_kg = (n_cao_mol * M_CACO3_G_MOL) / 1000.0
    m_co2_calc_kg = (n_cao_mol * M_CO2_G_MOL) / 1000.0
    m_slag_kg = m_sio2_slag_kg + m_al2o3_slag_kg + m_cao_req_kg

    # 4. Carbon & Oxygen Balance -> Blast O2/N2 & Top Gas CO/CO2
    m_carbon_in_kg = m_coke_c_kg + m_pci_c_kg
    m_carbon_fuel_gas_kg = m_carbon_in_kg - hm_c_kg
    if m_carbon_fuel_gas_kg <= 50.0:
        raise FurnaceBalanceError(
            "Fuel carbon input (Coke + PCI) is too small after hot metal carburization."
        )

    n_c_fuel_mol = (m_carbon_fuel_gas_kg * 1000.0) / ATOMIC_WEIGHTS_G_MOL["C"]
    eta_co = params.top_gas_co_utilization_pct / 100.0
    n_co2_fuel_mol = eta_co * n_c_fuel_mol
    n_co_mol = (1.0 - eta_co) * n_c_fuel_mol
    n_co2_total_mol = n_co2_fuel_mol + n_cao_mol

    # Atomic Oxygen needed in CO + CO2(fuel) vs Oxygen supplied by oxides + PCI O
    n_o_fuel_gas_mol = n_co_mol + 2.0 * n_co2_fuel_mol
    n_o_from_ore_mol = 3.0 * n_fe2o3_mol
    n_o_from_sio2_mol = 2.0 * n_si_reduced_mol
    n_o_from_pci_mol = (m_pci_o_kg * 1000.0) / ATOMIC_WEIGHTS_G_MOL["O"]

    n_o_from_blast_mol = n_o_fuel_gas_mol - (n_o_from_ore_mol + n_o_from_sio2_mol + n_o_from_pci_mol)
    if n_o_from_blast_mol <= 0.0:
        raise FurnaceBalanceError(
            "Top-gas CO utilization and oxide oxygen exceed fuel carbon demand; increase coke/PCI rate or reduce CO utilization."
        )

    n_o2_blast_mol = 0.5 * n_o_from_blast_mol
    o2_frac = params.blast_oxygen_pct / 100.0
    n_n2_blast_mol = n_o2_blast_mol * ((1.0 - o2_frac) / o2_frac)
    n_blast_total_mol = n_o2_blast_mol + n_n2_blast_mol

    m_blast_o2_kg = (n_o2_blast_mol * M_O2_G_MOL) / 1000.0
    m_blast_n2_kg = (n_n2_blast_mol * M_N2_G_MOL) / 1000.0
    m_blast_total_kg = m_blast_o2_kg + m_blast_n2_kg

    # Top gas products mass
    m_co_kg = (n_co_mol * M_CO_G_MOL) / 1000.0
    m_co2_kg = (n_co2_total_mol * M_CO2_G_MOL) / 1000.0
    m_h2o_out_kg = m_coke_h2o_kg + m_pci_h2o_kg
    m_top_gas_dry_mol = n_co_mol + n_co2_total_mol + n_n2_blast_mol

    # Ideal STP molar volume = 22.414 L/mol -> 0.022414 Nm3/mol
    blast_nm3 = n_blast_total_mol * 0.022414
    top_gas_dry_nm3 = m_top_gas_dry_mol * 0.022414
    co_vol_pct = (n_co_mol / m_top_gas_dry_mol) * 100.0
    co2_vol_pct = (n_co2_total_mol / m_top_gas_dry_mol) * 100.0
    n2_vol_pct = (n_n2_blast_mol / m_top_gas_dry_mol) * 100.0

    mass_in = {
        "Iron Ore Burden": m_ore_kg,
        "Metallurgical Coke": m_coke_kg,
        "PCI Coal": m_pci_kg,
        "Limestone Flux (CaCO3)": m_limestone_kg,
        "Dry Hot Blast (O2 + N2)": m_blast_total_kg,
    }
    mass_out = {
        "Hot Metal (Pig Iron)": 1000.0,
        "Molten Slag": m_slag_kg,
        "Top Gas CO": m_co_kg,
        "Top Gas CO2": m_co2_kg,
        "Top Gas N2": m_blast_n2_kg,
        "Moisture Vapor (H2O)": m_h2o_out_kg,
    }
    total_mass_in = sum(mass_in.values())
    total_mass_out = sum(mass_out.values())

    # 5. First-Law Heat Balance (298.15 K = 25.0 °C Reference, MJ/tHM)
    q_c_to_co_mj = (n_c_fuel_mol * DH_C_TO_CO_KJ_MOL) / 1000.0
    q_co_to_co2_mj = (n_co2_fuel_mol * DH_CO_TO_CO2_KJ_MOL) / 1000.0
    # Air mean heat capacity ~31.6 J/(mol*K) over 25..T_blast
    cp_blast_j_mol_k = 29.1 + 0.0024 * params.blast_temperature_c
    q_blast_mj = (n_blast_total_mol * cp_blast_j_mol_k * (params.blast_temperature_c - 25.0)) / 1e6
    q_slag_form_mj = (m_cao_req_kg * SLAG_FORMATION_EXO_KJ_KG_CAO) / 1000.0

    heat_input_mj = {
        "Primary C to CO Oxidation": q_c_to_co_mj,
        "Secondary CO to CO2 Oxidation": q_co_to_co2_mj,
        "Hot Blast Sensible Heat": q_blast_mj,
        "Slag Silicate Formation Heat": q_slag_form_mj,
    }
    total_heat_in = sum(heat_input_mj.values())

    # Heat Outputs (Endothermic reactions + Sensible/Latent product enthalpies)
    q_reduction_mj = (
        (n_fe2o3_mol * DH_FE2O3_DECOMP_KJ_MOL) + (n_si_reduced_mol * DH_SIO2_DECOMP_KJ_MOL)
    ) / 1000.0
    q_calc_mj = (n_cao_mol * DH_CACO3_CALC_KJ_MOL) / 1000.0
    q_moisture_mj = (m_h2o_out_kg * WATER_VAP_LATENT_298_KJ_KG) / 1000.0
    q_hm_mj = (1000.0 * (HM_SPECIFIC_HEAT_KJ_KG_K * (params.hot_metal_temp_c - 25.0) + HM_LATENT_HEAT_KJ_KG)) / 1000.0
    q_slag_mj = (m_slag_kg * (SLAG_SPECIFIC_HEAT_KJ_KG_K * (params.slag_temp_c - 25.0) + SLAG_LATENT_HEAT_KJ_KG)) / 1000.0

    # Top gas sensible enthalpy relative to 25 C
    dt_top = params.top_gas_temp_c - 25.0
    cp_gas_mean = (n_co_mol * 29.4 + n_co2_total_mol * 40.5 + n_n2_blast_mol * 29.3) / m_top_gas_dry_mol
    n_h2o_mol = (m_h2o_out_kg * 1000.0) / M_H2O_G_MOL
    q_top_gas_mj = ((m_top_gas_dry_mol * cp_gas_mean + n_h2o_mol * 34.0) * dt_top) / 1e6

    accounted_process_mj = q_reduction_mj + q_calc_mj + q_moisture_mj + q_hm_mj + q_slag_mj + q_top_gas_mj
    wall_loss_mj = total_heat_in - accounted_process_mj
    if wall_loss_mj < 0.0:
        raise FurnaceBalanceError(
            f"Thermal energy deficit ({wall_loss_mj:.1f} MJ/tHM): fuel carbon + hot blast heat cannot satisfy reduction and melting demands. Increase coke/PCI rate or blast temperature."
        )

    heat_output_mj = {
        "Oxide Reduction (Fe2O3 & SiO2)": q_reduction_mj,
        "Hot Metal Sensible & Latent": q_hm_mj,
        "Molten Slag Enthalpy": q_slag_mj,
        "Limestone Calcination": q_calc_mj,
        "Moisture Evaporation": q_moisture_mj,
        "Top Gas Sensible Heat": q_top_gas_mj,
        "Wall, Cooling & Shell Loss": wall_loss_mj,
    }
    total_heat_out = sum(heat_output_mj.values())
    useful_heat = q_reduction_mj + q_hm_mj + q_slag_mj
    thermal_eff_pct = (useful_heat / total_heat_in) * 100.0

    worked_steps = [
        {
            "step": "1",
            "title": "Hot Metal Basis & Iron Ore Requirement (Fe Conservation)",
            "formula": "m_Fe = 1000 × (1 - (%C + %Si)/100),   m_ore = [m_Fe × M(Fe2O3) / (2 M(Fe))] / (%Fe2O3 / 100)",
            "detail": (
                f"For 1,000 kg HM ({params.hot_metal_carbon_pct:.1f}% C, {params.hot_metal_silicon_pct:.1f}% Si): "
                f"m_Fe = {hm_fe_kg:.1f} kg ({n_fe2o3_mol:.1f} mol Fe2O3). Dividing by ore grade {params.ore_fe2o3_pct:.1f}% "
                f"requires {m_ore_kg:.1f} kg iron ore ({m_ore_gangue_kg:.1f} kg SiO2/Al2O3 gangue)."
            ),
        },
        {
            "step": "2",
            "title": "Slag Balance & Flux Calculation (Target Basicity B2)",
            "formula": "m_CaO = B2 × (m_SiO2,in - m_SiO2,reduced),   m_CaCO3 = m_CaO × M(CaCO3) / M(CaO)",
            "detail": (
                f"Remaining SiO2 in slag after {hm_si_kg:.1f} kg Si reduction is {m_sio2_slag_kg:.1f} kg. "
                f"To hold basicity B2 = {params.target_slag_basicity_b2:.2f}, required CaO = {m_cao_req_kg:.1f} kg, "
                f"giving {m_limestone_kg:.1f} kg limestone flux and {m_slag_kg:.1f} kg molten slag."
            ),
        },
        {
            "step": "3",
            "title": "Carbon & Oxygen Closure -> Blast Air & Top Gas",
            "formula": "n_O,blast = (n_CO + 2 n_CO2,fuel) - (n_O,ore + n_O,SiO2 + n_O,PCI)",
            "detail": (
                f"Gasified fuel carbon = {m_carbon_fuel_gas_kg:.1f} kg ({n_c_fuel_mol:.0f} mol). At CO utilization η_CO = {params.top_gas_co_utilization_pct:.1f}%, "
                f"dry top gas yields {n_co_mol/1000:.2f} kmol CO and {n_co2_total_mol/1000:.2f} kmol CO2 (including {n_cao_mol/1000:.2f} kmol from CaCO3). "
                f"Oxygen balance yields {blast_nm3:.1f} Nm³/tHM hot blast ({m_blast_total_kg:.1f} kg/tHM). Mass IN - Mass OUT = {total_mass_in - total_mass_out:.2e} kg."
            ),
        },
        {
            "step": "4",
            "title": "First-Law Enthalpy Balance (298.15 K Reference)",
            "formula": "Σ Q_in = Q(C→CO) + Q(CO→CO2) + Q_blast + Q_slag,form = Σ Q_process + Q_wall_loss",
            "detail": (
                f"Heat inputs total {total_heat_in:,.1f} MJ/tHM (Carbon oxidation {q_c_to_co_mj + q_co_to_co2_mj:,.1f} MJ + Hot Blast {q_blast_mj:,.1f} MJ + Slag form {q_slag_form_mj:.1f} MJ). "
                f"Accounted endothermic reduction, calcination, moisture, metal, slag, and off-gas outputs sum to {accounted_process_mj:,.1f} MJ/tHM, "
                f"leaving {wall_loss_mj:,.1f} MJ/tHM ({(wall_loss_mj/total_heat_in)*100:.1f}%) for cooling staves and shell wall heat losses."
            ),
        },
    ]

    assumptions = (
        "Basis: 1,000 kg (1 tHM) hot metal composed of Fe, C, and Si at steady state.",
        "Standard reference state: 298.15 K (25 °C) and 101.325 kPa.",
        "Ore gangue split assumed 72% SiO2 / 28% Al2O3; fuel ash split assumed 65% SiO2 / 35% Al2O3.",
        "Wall, tuyere cooling, and radiation losses represent First-Law energy closure (Q_in - Σ Q_accounted).",
    )

    return BlastFurnaceBalanceResult(
        mass_in_kg=mass_in,
        mass_out_kg=mass_out,
        total_mass_in_kg=total_mass_in,
        total_mass_out_kg=total_mass_out,
        mass_closure_diff_kg=total_mass_in - total_mass_out,
        blast_volume_nm3_thm=blast_nm3,
        top_gas_volume_nm3_thm=top_gas_dry_nm3,
        top_gas_co_vol_pct=co_vol_pct,
        top_gas_co2_vol_pct=co2_vol_pct,
        top_gas_n2_vol_pct=n2_vol_pct,
        slag_rate_kg_thm=m_slag_kg,
        limestone_rate_kg_thm=m_limestone_kg,
        iron_ore_rate_kg_thm=m_ore_kg,
        heat_input_mj=heat_input_mj,
        heat_output_mj=heat_output_mj,
        total_heat_input_mj=total_heat_in,
        total_accounted_process_heat_mj=accounted_process_mj,
        wall_and_cooling_loss_mj=wall_loss_mj,
        total_heat_output_mj=total_heat_out,
        thermal_efficiency_pct=thermal_eff_pct,
        worked_steps=worked_steps,
        assumptions=assumptions,
    )

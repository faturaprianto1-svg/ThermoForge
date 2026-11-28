"""Thermodynamic P-V process pathways, closed cycles, and van der Waals real-gas EOS."""

from dataclasses import dataclass
import math
from typing import Literal

from thermoforge.calculators.ideal_gas import GAS_CONSTANT

ProcessType = Literal["isothermal", "isobaric", "isochoric", "polytropic"]


class PVProcessError(ValueError):
    """Raised when P-V process parameters violate physical or EOS domain limits."""


@dataclass(frozen=True)
class RealGasSpec:
    """Real-gas critical constants (NIST Chemistry WebBook SRD 69) and adiabatic gamma."""

    formula: str
    name: str
    tc_k: float
    pc_pa: float
    gamma_300k: float
    source: str

    @property
    def vdw_a(self) -> float:
        """van der Waals attraction parameter a [Pa·m^6/mol^2]."""
        return (27.0 * (GAS_CONSTANT**2) * (self.tc_k**2)) / (64.0 * self.pc_pa)

    @property
    def vdw_b(self) -> float:
        """van der Waals co-volume parameter b [m^3/mol]."""
        return (GAS_CONSTANT * self.tc_k) / (8.0 * self.pc_pa)


# Verified experimental critical properties from NIST Chemistry WebBook (SRD 69)
REAL_GASES: dict[str, RealGasSpec] = {
    "CO2": RealGasSpec("CO2", "Carbon Dioxide", 304.18, 7.380e6, 1.29, "NIST WebBook SRD 69"),
    "CO": RealGasSpec("CO", "Carbon Monoxide", 132.85, 3.4935e6, 1.40, "NIST WebBook SRD 69"),
    "N2": RealGasSpec("N2", "Nitrogen", 126.19, 3.3958e6, 1.40, "NIST WebBook SRD 69"),
    "O2": RealGasSpec("O2", "Oxygen", 154.58, 5.043e6, 1.40, "NIST WebBook SRD 69"),
    "CH4": RealGasSpec("CH4", "Methane", 190.56, 4.599e6, 1.31, "NIST WebBook SRD 69"),
    "H2O": RealGasSpec("H2O", "Water Vapor", 647.14, 22.064e6, 1.33, "NIST WebBook SRD 69"),
}


@dataclass(frozen=True)
class PVProcessResult:
    """Result of an open/closed-system quasi-static P-V process curve evaluation."""

    process_type: str
    n_mol: float
    t1_k: float
    t2_k: float
    v1_m3: float
    v2_m3: float
    p1_pa: float
    p2_pa: float
    boundary_work_j: float
    polytropic_exponent: float | None
    volume_m3: tuple[float, ...]
    pressure_ideal_pa: tuple[float, ...]
    pressure_vdw_pa: tuple[float, ...] | None
    compressibility_z_vdw: tuple[float, ...] | None
    vdw_isothermal_work_j: float | None
    gas_formula: str | None


@dataclass(frozen=True)
class CycleProcessResult:
    """Result of a 4-state closed thermodynamic cycle on the P-V plane."""

    cycle_name: str
    states: tuple[dict[str, float], ...]
    volume_loop_m3: tuple[float, ...]
    pressure_loop_pa: tuple[float, ...]
    net_work_j: float
    heat_added_j: float
    thermal_efficiency: float
    assumptions: tuple[str, ...]


def _validate_pos(val: float, name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise TypeError(f"{name} must be a real number.")
    f = float(val)
    if not math.isfinite(f) or f <= 0:
        raise PVProcessError(f"{name} must be finite and greater than zero.")
    return f


def evaluate_vdw_pressure(
    n_mol: float,
    temperature_k: float,
    volume_m3: float,
    gas: RealGasSpec,
) -> tuple[float, float]:
    """Compute van der Waals pressure [Pa] and compressibility factor Z = PV/(nRT)."""
    b_total = n_mol * gas.vdw_b
    if volume_m3 <= b_total * 1.02:
        raise PVProcessError(
            f"Volume ({volume_m3:.5g} m³) approaches or falls below van der Waals co-volume "
            f"nb = {b_total:.5g} m³ for {gas.formula}."
        )
    p_vdw = (n_mol * GAS_CONSTANT * temperature_k) / (volume_m3 - b_total) - (
        gas.vdw_a * (n_mol**2) / (volume_m3**2)
    )
    z = (p_vdw * volume_m3) / (n_mol * GAS_CONSTANT * temperature_k)
    return p_vdw, z


def simulate_pv_process(
    process_type: ProcessType,
    n_mol: float,
    t1_k: float,
    v1_m3: float,
    v2_m3: float,
    t2_k_isochoric: float | None = None,
    polytropic_k: float = 1.4,
    gas_formula: str | None = "CO2",
    n_points: int = 80,
) -> PVProcessResult:
    """Simulate quasi-static ideal-gas P-V trajectory, boundary work ∫PdV, and optional vdW comparison."""
    n_mol = _validate_pos(n_mol, "Molar amount")
    t1_k = _validate_pos(t1_k, "Initial temperature")
    v1_m3 = _validate_pos(v1_m3, "Initial volume")
    v2_m3 = _validate_pos(v2_m3, "Final volume")
    if n_points < 10:
        raise PVProcessError("n_points must be at least 10.")

    p1 = (n_mol * GAS_CONSTANT * t1_k) / v1_m3
    gas_spec = REAL_GASES.get(gas_formula) if gas_formula else None

    if process_type == "isochoric":
        t2 = _validate_pos(t2_k_isochoric if t2_k_isochoric is not None else t1_k * 1.6, "Final temperature")
        p2 = (n_mol * GAS_CONSTANT * t2) / v1_m3
        vols = tuple([v1_m3] * n_points)
        temps = [t1_k + i * (t2 - t1_k) / (n_points - 1) for i in range(n_points)]
        p_ideal = tuple(p1 + i * (p2 - p1) / (n_points - 1) for i in range(n_points))
        work_j = 0.0
        exp_used = None
        v2_eff = v1_m3
    else:
        if abs(v2_m3 - v1_m3) < 1e-12:
            raise PVProcessError("Final volume V₂ must differ from V₁ for non-isochoric processes.")
        vols = tuple(v1_m3 + i * (v2_m3 - v1_m3) / (n_points - 1) for i in range(n_points))
        v2_eff = v2_m3

        if process_type == "isothermal":
            t2 = t1_k
            temps = [t1_k] * n_points
            p_ideal = tuple((n_mol * GAS_CONSTANT * t1_k) / v for v in vols)
            p2 = p_ideal[-1]
            work_j = n_mol * GAS_CONSTANT * t1_k * math.log(v2_eff / v1_m3)
            exp_used = 1.0
        elif process_type == "isobaric":
            p2 = p1
            p_ideal = tuple([p1] * n_points)
            temps = [(p1 * v) / (n_mol * GAS_CONSTANT) for v in vols]
            t2 = temps[-1]
            work_j = p1 * (v2_eff - v1_m3)
            exp_used = 0.0
        elif process_type == "polytropic":
            k = float(polytropic_k)
            if not math.isfinite(k) or k < 0:
                raise PVProcessError("Polytropic exponent k must be finite and non-negative.")
            if abs(k - 1.0) < 1e-6:
                t2 = t1_k
                temps = [t1_k] * n_points
                p_ideal = tuple((n_mol * GAS_CONSTANT * t1_k) / v for v in vols)
                p2 = p_ideal[-1]
                work_j = n_mol * GAS_CONSTANT * t1_k * math.log(v2_eff / v1_m3)
            else:
                p_ideal = tuple(p1 * ((v1_m3 / v) ** k) for v in vols)
                p2 = p_ideal[-1]
                temps = [(p * v) / (n_mol * GAS_CONSTANT) for p, v in zip(p_ideal, vols)]
                t2 = temps[-1]
                work_j = (p2 * v2_eff - p1 * v1_m3) / (1.0 - k)
            exp_used = k
        else:
            raise PVProcessError(f"Unsupported process type: {process_type!r}")

    p_vdw_list: list[float] | None = None
    z_vdw_list: list[float] | None = None
    vdw_iso_work: float | None = None
    if gas_spec is not None:
        p_vdw_list = []
        z_vdw_list = []
        for v, t in zip(vols, temps):
            pv, zv = evaluate_vdw_pressure(n_mol, t, v, gas_spec)
            p_vdw_list.append(pv)
            z_vdw_list.append(zv)
        if process_type == "isothermal":
            b_tot = n_mol * gas_spec.vdw_b
            vdw_iso_work = n_mol * GAS_CONSTANT * t1_k * math.log(
                (v2_eff - b_tot) / (v1_m3 - b_tot)
            ) + gas_spec.vdw_a * (n_mol**2) * (1.0 / v2_eff - 1.0 / v1_m3)

    return PVProcessResult(
        process_type=process_type,
        n_mol=n_mol,
        t1_k=t1_k,
        t2_k=t2,
        v1_m3=v1_m3,
        v2_m3=v2_eff,
        p1_pa=p1,
        p2_pa=p2,
        boundary_work_j=work_j,
        polytropic_exponent=exp_used,
        volume_m3=vols,
        pressure_ideal_pa=p_ideal,
        pressure_vdw_pa=tuple(p_vdw_list) if p_vdw_list is not None else None,
        compressibility_z_vdw=tuple(z_vdw_list) if z_vdw_list is not None else None,
        vdw_isothermal_work_j=vdw_iso_work,
        gas_formula=gas_spec.formula if gas_spec else None,
    )


def simulate_carnot_cycle(
    n_mol: float,
    t_hot_k: float,
    t_cold_k: float,
    v1_m3: float,
    v2_m3: float,
    gamma: float = 1.4,
    pts_per_leg: int = 35,
) -> CycleProcessResult:
    """Compute a 4-step reversible Carnot heat engine cycle on the P-V diagram."""
    n_mol = _validate_pos(n_mol, "Molar amount")
    t_hot_k = _validate_pos(t_hot_k, "Hot reservoir temperature")
    t_cold_k = _validate_pos(t_cold_k, "Cold reservoir temperature")
    v1_m3 = _validate_pos(v1_m3, "State 1 volume")
    v2_m3 = _validate_pos(v2_m3, "State 2 volume")
    if t_hot_k <= t_cold_k:
        raise PVProcessError("Hot temperature T_H must exceed cold temperature T_C.")
    if v2_m3 <= v1_m3:
        raise PVProcessError("Isothermal expansion requires V₂ > V₁.")
    if gamma <= 1.0:
        raise PVProcessError("Heat capacity ratio gamma must be greater than 1.0.")

    # State volumes & pressures
    p1 = (n_mol * GAS_CONSTANT * t_hot_k) / v1_m3
    p2 = (n_mol * GAS_CONSTANT * t_hot_k) / v2_m3
    ratio_t = (t_hot_k / t_cold_k) ** (1.0 / (gamma - 1.0))
    v3 = v2_m3 * ratio_t
    v4 = v1_m3 * ratio_t
    p3 = (n_mol * GAS_CONSTANT * t_cold_k) / v3
    p4 = (n_mol * GAS_CONSTANT * t_cold_k) / v4

    v_loop: list[float] = []
    p_loop: list[float] = []

    # 1 -> 2 Isothermal expansion at T_H
    for i in range(pts_per_leg):
        v = v1_m3 + i * (v2_m3 - v1_m3) / (pts_per_leg - 1)
        v_loop.append(v)
        p_loop.append((n_mol * GAS_CONSTANT * t_hot_k) / v)
    # 2 -> 3 Adiabatic expansion
    for i in range(1, pts_per_leg):
        v = v2_m3 + i * (v3 - v2_m3) / (pts_per_leg - 1)
        v_loop.append(v)
        p_loop.append(p2 * ((v2_m3 / v) ** gamma))
    # 3 -> 4 Isothermal compression at T_C
    for i in range(1, pts_per_leg):
        v = v3 + i * (v4 - v3) / (pts_per_leg - 1)
        v_loop.append(v)
        p_loop.append((n_mol * GAS_CONSTANT * t_cold_k) / v)
    # 4 -> 1 Adiabatic compression
    for i in range(1, pts_per_leg):
        v = v4 + i * (v1_m3 - v4) / (pts_per_leg - 1)
        v_loop.append(v)
        p_loop.append(p4 * ((v4 / v) ** gamma))

    qh = n_mol * GAS_CONSTANT * t_hot_k * math.log(v2_m3 / v1_m3)
    qc = n_mol * GAS_CONSTANT * t_cold_k * math.log(v4 / v3)  # negative
    w_net = qh + qc
    eta = 1.0 - (t_cold_k / t_hot_k)

    states = (
        {"state": 1, "V_m3": v1_m3, "P_pa": p1, "T_k": t_hot_k},
        {"state": 2, "V_m3": v2_m3, "P_pa": p2, "T_k": t_hot_k},
        {"state": 3, "V_m3": v3, "P_pa": p3, "T_k": t_cold_k},
        {"state": 4, "V_m3": v4, "P_pa": p4, "T_k": t_cold_k},
    )

    return CycleProcessResult(
        cycle_name="Reversible Carnot Cycle",
        states=states,
        volume_loop_m3=tuple(v_loop),
        pressure_loop_pa=tuple(p_loop),
        net_work_j=w_net,
        heat_added_j=qh,
        thermal_efficiency=eta,
        assumptions=(
            "Ideal gas with constant heat-capacity ratio gamma.",
            "Internally and externally reversible isothermal & adiabatic legs.",
        ),
    )


def simulate_otto_cycle(
    n_mol: float,
    t1_k: float,
    v1_m3: float,
    compression_ratio: float,
    t3_peak_k: float,
    gamma: float = 1.4,
    pts_per_leg: int = 35,
) -> CycleProcessResult:
    """Compute an air-standard ideal Otto cycle (1->2 isentropic, 2->3 v=const, 3->4 isentropic, 4->1 v=const)."""
    n_mol = _validate_pos(n_mol, "Molar amount")
    t1_k = _validate_pos(t1_k, "Intake temperature T1")
    v1_m3 = _validate_pos(v1_m3, "Maximum cylinder volume V1")
    t3_peak_k = _validate_pos(t3_peak_k, "Peak combustion temperature T3")
    if compression_ratio <= 1.1:
        raise PVProcessError("Compression ratio r must exceed 1.1.")
    if gamma <= 1.0:
        raise PVProcessError("Heat capacity ratio gamma must exceed 1.0.")

    v2 = v1_m3 / compression_ratio
    p1 = (n_mol * GAS_CONSTANT * t1_k) / v1_m3
    t2 = t1_k * (compression_ratio ** (gamma - 1.0))
    if t3_peak_k <= t2:
        raise PVProcessError(f"Peak temperature T3 ({t3_peak_k:.1f} K) must exceed post-compression T2 ({t2:.1f} K).")
    p2 = (n_mol * GAS_CONSTANT * t2) / v2
    p3 = (n_mol * GAS_CONSTANT * t3_peak_k) / v2
    t4 = t3_peak_k * ((1.0 / compression_ratio) ** (gamma - 1.0))
    p4 = (n_mol * GAS_CONSTANT * t4) / v1_m3

    v_loop: list[float] = []
    p_loop: list[float] = []

    # 1 -> 2 Isentropic compression
    for i in range(pts_per_leg):
        v = v1_m3 + i * (v2 - v1_m3) / (pts_per_leg - 1)
        v_loop.append(v)
        p_loop.append(p1 * ((v1_m3 / v) ** gamma))
    # 2 -> 3 Isochoric heat addition
    for i in range(1, pts_per_leg):
        p = p2 + i * (p3 - p2) / (pts_per_leg - 1)
        v_loop.append(v2)
        p_loop.append(p)
    # 3 -> 4 Isentropic expansion
    for i in range(1, pts_per_leg):
        v = v2 + i * (v1_m3 - v2) / (pts_per_leg - 1)
        v_loop.append(v)
        p_loop.append(p3 * ((v2 / v) ** gamma))
    # 4 -> 1 Isochoric heat rejection
    for i in range(1, pts_per_leg):
        p = p4 + i * (p1 - p4) / (pts_per_leg - 1)
        v_loop.append(v1_m3)
        p_loop.append(p)

    cv_molar = GAS_CONSTANT / (gamma - 1.0)
    q_in = n_mol * cv_molar * (t3_peak_k - t2)
    q_out = n_mol * cv_molar * (t4 - t1_k)
    w_net = q_in - q_out
    eta = 1.0 - (1.0 / (compression_ratio ** (gamma - 1.0)))

    states = (
        {"state": 1, "V_m3": v1_m3, "P_pa": p1, "T_k": t1_k},
        {"state": 2, "V_m3": v2, "P_pa": p2, "T_k": t2},
        {"state": 3, "V_m3": v2, "P_pa": p3, "T_k": t3_peak_k},
        {"state": 4, "V_m3": v1_m3, "P_pa": p4, "T_k": t4},
    )

    return CycleProcessResult(
        cycle_name="Air-Standard Ideal Otto Cycle",
        states=states,
        volume_loop_m3=tuple(v_loop),
        pressure_loop_pa=tuple(p_loop),
        net_work_j=w_net,
        heat_added_j=q_in,
        thermal_efficiency=eta,
        assumptions=(
            "Air-standard cold ideal gas assumptions (constant Cv and gamma).",
            "Combustion and exhaust modeled as reversible constant-volume heat transfers.",
        ),
    )

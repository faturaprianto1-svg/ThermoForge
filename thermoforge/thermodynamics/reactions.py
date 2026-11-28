"""Metallurgical reaction definitions, Gibbs energy, equilibrium constant, and oxygen potential calculations."""

from dataclasses import dataclass
import math
from typing import Any

from thermoforge.calculators.ideal_gas import GAS_CONSTANT
from thermoforge.thermodynamics.data_loader import (
    JanafDatabase,
    MissingThermodynamicDataError,
    ThermodynamicRangeError,
    get_default_database,
)
from thermoforge.thermodynamics.stoichiometry import (
    StoichiometryError,
    validate_reaction_balance,
)


@dataclass(frozen=True)
class ReactionSpeciesTerm:
    """One species participating in a reaction with phase-qualified NIST-JANAF key."""

    formula: str
    phase: str
    coefficient: float

    @property
    def species_key(self) -> str:
        return f"{self.formula}({self.phase})"


@dataclass(frozen=True)
class ReactionDefinition:
    """Balanced reaction specification tied to furnace zones and NIST-JANAF data."""

    reaction_id: str
    name: str
    equation_display: str
    furnace_zone: str
    reactants: tuple[ReactionSpeciesTerm, ...]
    products: tuple[ReactionSpeciesTerm, ...]
    description: str
    is_simplified: bool = False
    limitation_note: str = ""


@dataclass(frozen=True)
class ReactionEvaluationResult:
    """Structured deterministic thermodynamic result for a reaction at temperature T."""

    reaction_id: str
    equation_display: str
    temperature_k: float
    valid_min_k: float
    valid_max_k: float
    delta_r_h_kj_mol: float
    delta_r_s_j_mol_k: float
    delta_r_cp_j_mol_k: float
    delta_r_g_std_kj_mol: float
    ln_k: float
    log10_k: float
    k_eq: float | None
    reaction_quotient_q: float | None
    delta_r_g_actual_kj_mol: float | None
    interpolated: bool
    species_sources: tuple[dict[str, str], ...]
    assumptions: tuple[str, ...]


REACTIONS: dict[str, ReactionDefinition] = {
    "hematite_to_magnetite": ReactionDefinition(
        reaction_id="hematite_to_magnetite",
        name="Hematite Indirect Reduction to Magnetite",
        equation_display="3 Fe₂O₃(cr) + CO(g) → 2 Fe₃O₄(cr) + CO₂(g)",
        furnace_zone="Upper Stack",
        reactants=(
            ReactionSpeciesTerm("Fe2O3", "cr", 3.0),
            ReactionSpeciesTerm("CO", "g", 1.0),
        ),
        products=(
            ReactionSpeciesTerm("Fe3O4", "cr", 2.0),
            ReactionSpeciesTerm("CO2", "g", 1.0),
        ),
        description="First macroscopic reduction step of hematite ore descending in the upper shaft.",
        limitation_note="Pure solid phases assumed at unit activity; real ores contain gangue and porosity gradients.",
    ),
    "magnetite_to_wustite": ReactionDefinition(
        reaction_id="magnetite_to_wustite",
        name="Magnetite Indirect Reduction to Stoichiometric FeO",
        equation_display="Fe₃O₄(cr) + CO(g) → 3 FeO(cr) + CO₂(g)",
        furnace_zone="Middle Stack",
        reactants=(
            ReactionSpeciesTerm("Fe3O4", "cr", 1.0),
            ReactionSpeciesTerm("CO", "g", 1.0),
        ),
        products=(
            ReactionSpeciesTerm("FeO", "cr", 3.0),
            ReactionSpeciesTerm("CO2", "g", 1.0),
        ),
        description="Reduction of magnetite to wüstite (represented here with stoichiometric FeO(cr) below 1650 K).",
        is_simplified=True,
        limitation_note="Real wüstite is non-stoichiometric Fe(1-x)O and is thermodynamically unstable below ~843 K (disproportionates to Fe + Fe3O4).",
    ),
    "wustite_stoich_to_iron": ReactionDefinition(
        reaction_id="wustite_stoich_to_iron",
        name="Stoichiometric FeO Indirect Reduction to Metallic Iron",
        equation_display="FeO(cr) + CO(g) → Fe(ref) + CO₂(g)",
        furnace_zone="Lower Stack / Belly",
        reactants=(
            ReactionSpeciesTerm("FeO", "cr", 1.0),
            ReactionSpeciesTerm("CO", "g", 1.0),
        ),
        products=(
            ReactionSpeciesTerm("Fe", "ref", 1.0),
            ReactionSpeciesTerm("CO2", "g", 1.0),
        ),
        description="Final indirect reduction stage converting wüstite to solid metallic iron.",
        is_simplified=True,
        limitation_note="Valid up to FeO(cr) melting point (1650 K). Uses unit activity for solid phases and ignores carbon dissolution into iron.",
    ),
    "wustite_nonstoich_to_iron": ReactionDefinition(
        reaction_id="wustite_nonstoich_to_iron",
        name="Non-Stoichiometric Wüstite (Fe₀.₉₄₇O) Indirect Reduction",
        equation_display="Fe₀.₉₄₇O(cr) + CO(g) → 0.947 Fe(ref) + CO₂(g)",
        furnace_zone="Lower Stack / Belly",
        reactants=(
            ReactionSpeciesTerm("Fe0.947O", "cr", 1.0),
            ReactionSpeciesTerm("CO", "g", 1.0),
        ),
        products=(
            ReactionSpeciesTerm("Fe", "ref", 0.947),
            ReactionSpeciesTerm("CO2", "g", 1.0),
        ),
        description="Uses NIST-JANAF Fe-001 non-stoichiometric wüstite data for more realistic iron-oxygen stoichiometry.",
        limitation_note="Wüstite is unstable below ~843 K; JANAF Fe-001 crystal data bounded at 1650 K.",
    ),
    "boudouard": ReactionDefinition(
        reaction_id="boudouard",
        name="Boudouard Carbon Solution-Loss Reaction",
        equation_display="C(ref) + CO₂(g) → 2 CO(g)",
        furnace_zone="Bosh / Lower Stack",
        reactants=(
            ReactionSpeciesTerm("C", "ref", 1.0),
            ReactionSpeciesTerm("CO2", "g", 1.0),
        ),
        products=(
            ReactionSpeciesTerm("CO", "g", 2.0),
        ),
        description="Endothermic regeneration of CO reducing gas from CO₂ reacting with metallurgical coke.",
        limitation_note="Pure graphite reference state used for coke carbon (ignores ash and graphitization degree).",
    ),
    "coke_combustion": ReactionDefinition(
        reaction_id="coke_combustion",
        name="Complete Carbon Combustion (Coke Oxidation)",
        equation_display="C(ref) + O₂(ref) → CO₂(g)",
        furnace_zone="Tuyere / Raceway",
        reactants=(
            ReactionSpeciesTerm("C", "ref", 1.0),
            ReactionSpeciesTerm("O2", "ref", 1.0),
        ),
        products=(
            ReactionSpeciesTerm("CO2", "g", 1.0),
        ),
        description="Initial exothermic combustion of coke with hot blast oxygen near the tuyeres.",
        limitation_note="In the raceway, excess hot coke rapidly converts formed CO₂ to CO via the Boudouard reaction.",
    ),
    "coke_partial_oxidation": ReactionDefinition(
        reaction_id="coke_partial_oxidation",
        name="Net Raceway Gasification to CO",
        equation_display="2 C(ref) + O₂(ref) → 2 CO(g)",
        furnace_zone="Raceway",
        reactants=(
            ReactionSpeciesTerm("C", "ref", 2.0),
            ReactionSpeciesTerm("O2", "ref", 1.0),
        ),
        products=(
            ReactionSpeciesTerm("CO", "g", 2.0),
        ),
        description="Overall stoichiometry of raceway combustion + Boudouard gasification producing reducing CO.",
        limitation_note="Graphite reference state used for carbon; ignores moisture/PCI reactions.",
    ),
    "direct_reduction_feo": ReactionDefinition(
        reaction_id="direct_reduction_feo",
        name="Direct Reduction of Solid FeO by Carbon",
        equation_display="FeO(cr) + C(ref) → Fe(ref) + CO(g)",
        furnace_zone="Bosh / Lower Furnace",
        reactants=(
            ReactionSpeciesTerm("FeO", "cr", 1.0),
            ReactionSpeciesTerm("C", "ref", 1.0),
        ),
        products=(
            ReactionSpeciesTerm("Fe", "ref", 1.0),
            ReactionSpeciesTerm("CO", "g", 1.0),
        ),
        description="Strongly endothermic overall direct reduction coupled with Boudouard regeneration below 1650 K.",
        is_simplified=True,
        limitation_note="Valid for solid FeO(cr) up to 1650 K; above 1650 K liquid FeO(l) slag reduction applies.",
    ),
    "direct_reduction_feo_liquid": ReactionDefinition(
        reaction_id="direct_reduction_feo_liquid",
        name="Direct Reduction of Liquid FeO(l) by Carbon",
        equation_display="FeO(l) + C(ref) → Fe(ref) + CO(g)",
        furnace_zone="Bosh / Hearth Interface",
        reactants=(
            ReactionSpeciesTerm("FeO", "l", 1.0),
            ReactionSpeciesTerm("C", "ref", 1.0),
        ),
        products=(
            ReactionSpeciesTerm("Fe", "ref", 1.0),
            ReactionSpeciesTerm("CO", "g", 1.0),
        ),
        description="Direct reduction of molten FeO(l) at high temperatures (>1650 K) using liquid Fe-019 table.",
        is_simplified=True,
        limitation_note="Pure FeO(l) standard state used; actual slag FeO activity is depressed by CaO-SiO2-Al2O3 dilution.",
    ),
    "slag_calcium_silicate": ReactionDefinition(
        reaction_id="slag_calcium_silicate",
        name="Flux-Gangue Slag Representation (CaO + SiO₂ → CaSiO₃)",
        equation_display="CaO(cr) + SiO₂(cr) → CaSiO₃(cr)",
        furnace_zone="Bosh / Hearth Slag",
        reactants=(
            ReactionSpeciesTerm("CaO", "cr", 1.0),
            ReactionSpeciesTerm("SiO2", "cr_quartz", 1.0),
        ),
        products=(
            ReactionSpeciesTerm("CaSiO3", "cr", 1.0),
        ),
        description="Illustrative slag formation between calcined limestone flux and silica gangue.",
        is_simplified=True,
        limitation_note=(
            "UNAVAILABLE IN NIST-JANAF SRD 13: CaO(cr) and SiO2(cr) are present in NIST-JANAF, "
            "but CaSiO3 has no NIST-JANAF table. Thermodynamic evaluation is intentionally blocked "
            "to preserve data provenance."
        ),
    ),
}


def validate_all_reactions() -> None:
    """Verify elemental conservation for every reaction in the catalog."""
    for rxn in REACTIONS.values():
        r_map = {t.formula: t.coefficient for t in rxn.reactants}
        p_map = {t.formula: t.coefficient for t in rxn.products}
        report = validate_reaction_balance(r_map, p_map)
        if not report.is_balanced:
            raise StoichiometryError(
                f"Reaction {rxn.reaction_id!r} is unbalanced: {report.imbalances}"
            )


validate_all_reactions()


def get_reaction_availability(
    reaction_id: str,
    db: JanafDatabase | None = None,
) -> dict[str, Any]:
    """Check whether all species/phases exist in NIST-JANAF and return the common valid T interval."""
    if reaction_id not in REACTIONS:
        raise KeyError(f"Unknown reaction: {reaction_id!r}")
    database = db or get_default_database()
    rxn = REACTIONS[reaction_id]
    missing: list[str] = []
    tables = []
    for term in (*rxn.reactants, *rxn.products):
        if not database.has(term.species_key):
            missing.append(term.species_key)
        else:
            tables.append(database.get(term.species_key))

    if missing:
        return {
            "available": False,
            "missing_species": tuple(missing),
            "valid_min_k": None,
            "valid_max_k": None,
            "reason": (
                f"Species/phase {', '.join(missing)} not present in NIST-JANAF SRD 13 dataset. "
                f"ThermoForge refuses to fabricate replacement data."
            ),
        }

    t_min = max(t.valid_min_k for t in tables)
    t_max = min(t.valid_max_k for t in tables)
    return {
        "available": t_min <= t_max,
        "missing_species": (),
        "valid_min_k": t_min,
        "valid_max_k": t_max,
        "reason": "" if t_min <= t_max else "No overlapping valid temperature interval across phases.",
    }


def evaluate_reaction(
    reaction_id: str,
    temperature_k: float,
    gas_partial_pressures_bar: dict[str, float] | None = None,
    p_std_bar: float = 1.0,
    db: JanafDatabase | None = None,
) -> ReactionEvaluationResult:
    """Evaluate ΔrH°, ΔrS°, ΔrCp°, ΔrG°, K, and optional ΔrG(T, Q) strictly from NIST-JANAF."""
    if reaction_id not in REACTIONS:
        raise KeyError(f"Unknown reaction: {reaction_id!r}")
    if p_std_bar <= 0:
        raise ValueError("Standard pressure p_std_bar must be positive.")

    database = db or get_default_database()
    rxn = REACTIONS[reaction_id]
    avail = get_reaction_availability(reaction_id, database)
    if not avail["available"]:
        raise MissingThermodynamicDataError(avail["reason"])

    v_min = avail["valid_min_k"]
    v_max = avail["valid_max_k"]
    if temperature_k < v_min - 1e-9 or temperature_k > v_max + 1e-9:
        raise ThermodynamicRangeError(
            f"Temperature {temperature_k:.2f} K is outside overlapping NIST-JANAF range "
            f"[{v_min:.2f} K, {v_max:.2f} K] for {rxn.equation_display}."
        )

    dh = 0.0
    ds = 0.0
    dcp = 0.0
    interpolated = False
    sources: list[dict[str, str]] = []

    for sign, terms in ((-1.0, rxn.reactants), (1.0, rxn.products)):
        for term in terms:
            tbl = database.get(term.species_key)
            props = tbl.evaluate_at(temperature_k)
            dh += sign * term.coefficient * props["h_abs_kj_mol"]
            ds += sign * term.coefficient * props["s_j_mol_k"]
            dcp += sign * term.coefficient * props["cp_j_mol_k"]
            interpolated = interpolated or bool(props["interpolated"])
            sources.append(
                {
                    "species": term.species_key,
                    "table_id": tbl.table_id,
                    "url": tbl.source_url,
                    "range_k": f"{tbl.valid_min_k:.2f}-{tbl.valid_max_k:.0f} K",
                }
            )

    dg_std = dh - temperature_k * ds / 1000.0
    ln_k = -(dg_std * 1000.0) / (GAS_CONSTANT * temperature_k)
    log10_k = ln_k / math.log(10.0)
    k_eq = math.exp(ln_k) if -700.0 <= ln_k <= 700.0 else None

    q_val: float | None = None
    dg_actual: float | None = None
    assumptions = [
        "Standard state: 0.1 MPa (1.0 bar) ideal gas standard pressure; pure condensed phases at unit activity (a = 1).",
        "Values strictly reflect standard/assumed equilibrium driving force, not reaction rate or furnace conversion.",
    ]
    if rxn.limitation_note:
        assumptions.append(rxn.limitation_note)

    if gas_partial_pressures_bar is not None:
        q_acc = 1.0
        gas_terms_present = False
        for sign, terms in ((-1.0, rxn.reactants), (1.0, rxn.products)):
            for term in terms:
                if term.phase in ("g", "ref") and term.formula in ("CO", "CO2", "O2"):
                    gas_terms_present = True
                    p_i = gas_partial_pressures_bar.get(term.formula)
                    if p_i is None or p_i <= 0:
                        raise ValueError(
                            f"Positive partial pressure required for gas species {term.formula!r} to compute Q."
                        )
                    activity = p_i / p_std_bar
                    q_acc *= activity ** (sign * term.coefficient)
        if gas_terms_present:
            q_val = q_acc
            dg_actual = dg_std + (GAS_CONSTANT * temperature_k * math.log(q_val)) / 1000.0
            assumptions.append(
                f"Non-standard ΔrG = ΔrG° + RT ln(Q) computed with Q = {q_val:.4g} assuming ideal gas mixture (f_i ≈ p_i)."
            )

    return ReactionEvaluationResult(
        reaction_id=reaction_id,
        equation_display=rxn.equation_display,
        temperature_k=float(temperature_k),
        valid_min_k=v_min,
        valid_max_k=v_max,
        delta_r_h_kj_mol=dh,
        delta_r_s_j_mol_k=ds,
        delta_r_cp_j_mol_k=dcp,
        delta_r_g_std_kj_mol=dg_std,
        ln_k=ln_k,
        log10_k=log10_k,
        k_eq=k_eq,
        reaction_quotient_q=q_val,
        delta_r_g_actual_kj_mol=dg_actual,
        interpolated=interpolated,
        species_sources=tuple(sources),
        assumptions=tuple(assumptions),
    )


def evaluate_reaction_curve(
    reaction_id: str,
    t_min_k: float,
    t_max_k: float,
    n_points: int = 41,
    gas_partial_pressures_bar: dict[str, float] | None = None,
    db: JanafDatabase | None = None,
) -> list[ReactionEvaluationResult]:
    """Sample a reaction across [t_min_k, t_max_k] within its valid NIST-JANAF interval."""
    if n_points < 2:
        raise ValueError("n_points must be at least 2.")
    if t_max_k <= t_min_k:
        raise ValueError("t_max_k must be strictly greater than t_min_k.")
    step = (t_max_k - t_min_k) / (n_points - 1)
    return [
        evaluate_reaction(
            reaction_id,
            t_min_k + i * step,
            gas_partial_pressures_bar=gas_partial_pressures_bar,
            db=db,
        )
        for i in range(n_points)
    ]


def compute_baur_glassner_curves(
    t_min_k: float = 700.0,
    t_max_k: float = 1500.0,
    n_points: int = 41,
    total_c_gas_pressure_bar: float = 1.0,
    db: JanafDatabase | None = None,
) -> dict[str, list[float]]:
    """Compute NIST-JANAF equilibrium CO/(CO+CO2) curves for Fe-O-C reduction & Boudouard."""
    if total_c_gas_pressure_bar <= 0:
        raise ValueError("total_c_gas_pressure_bar must be positive.")
    database = db or get_default_database()

    temps = [t_min_k + i * (t_max_k - t_min_k) / (n_points - 1) for i in range(n_points)]
    hematite_co_pct: list[float] = []
    magnetite_co_pct: list[float] = []
    wustite_co_pct: list[float] = []
    boudouard_co_pct: list[float] = []

    for t in temps:
        # For MO_x + CO -> MO_{x-1} + CO2: K = pCO2 / pCO => x_CO = 1 / (1 + K)
        for rxn_id, bucket in (
            ("hematite_to_magnetite", hematite_co_pct),
            ("magnetite_to_wustite", magnetite_co_pct),
            ("wustite_nonstoich_to_iron", wustite_co_pct),
        ):
            res = evaluate_reaction(rxn_id, t, db=database)
            k = math.exp(max(-60.0, min(60.0, res.ln_k)))
            bucket.append(100.0 / (1.0 + k))

        # Boudouard: C + CO2 -> 2 CO => Kp = pCO^2 / pCO2 = P_tot * x^2 / (1 - x)
        boud = evaluate_reaction("boudouard", t, db=database)
        kp = math.exp(max(-60.0, min(60.0, boud.ln_k)))
        a = total_c_gas_pressure_bar
        # a*x^2 + kp*x - kp = 0
        disc = kp * kp + 4.0 * a * kp
        x_co = (-kp + math.sqrt(disc)) / (2.0 * a)
        boudouard_co_pct.append(100.0 * max(0.0, min(1.0, x_co)))

    return {
        "temperature_k": temps,
        "hematite_magnetite_co_pct": hematite_co_pct,
        "magnetite_wustite_co_pct": magnetite_co_pct,
        "wustite_iron_co_pct": wustite_co_pct,
        "boudouard_co_pct": boudouard_co_pct,
    }

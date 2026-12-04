"""Research Laboratory analytical inspection helpers and conceptual metallurgical guides.

All composition, slag, XRF-style, and microstructure panels in this module are derived
strictly from deterministic engineering/charge models and educational heuristics. They
explicitly mark that NO physical laboratory, XRD, SEM, wet-chemistry, or XRF assay has
been performed, and never depend on collectible rarity.
"""

from __future__ import annotations

from typing import Any, Mapping

from thermoforge.game.blast_furnace.inventory import PRODUCT_CATEGORIES
from thermoforge.game.blast_furnace.materials import RAW_MATERIALS_BY_ID
from thermoforge.game.blast_furnace.recipes import ExperimentValidationError

MAX_RESEARCH_NOTE_CHARS = 2000
_CACO3_TO_CAO_FACTOR = 56.077 / 100.086


def validate_research_notes(notes: str) -> str:
    """Sanitize and validate researcher laboratory journal notes for a specimen."""
    if not isinstance(notes, str):
        raise ExperimentValidationError("Research notes must be text.")
    cleaned = notes.replace("\r\n", "\n").replace("\r", "\n").strip()
    if len(cleaned) > MAX_RESEARCH_NOTE_CHARS:
        raise ExperimentValidationError(
            f"Research notes cannot exceed {MAX_RESEARCH_NOTE_CHARS} characters (got {len(cleaned)})."
        )
    return cleaned


def build_simulated_xrf_profile(specimen: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Build educational XRF-style elemental breakdown from deterministic composition estimates."""
    comp = dict(specimen.get("chemical_composition") or {})
    fe_pct = round(float(comp.get("Fe_wt_pct", 0.0) or 0.0), 2)
    c_pct = round(float(comp.get("C_wt_pct", 0.0) or 0.0), 2)
    si_pct = round(float(comp.get("Si_est_wt_pct", 0.0) or 0.0), 2)
    trace_pct = round(float(comp.get("Mn_S_P_trace_est_wt_pct", 0.0) or 0.0), 2)

    return [
        {
            "symbol": "Fe",
            "element": "Iron (K-alpha 6.40 keV ref)",
            "estimated_wt_pct": fe_pct,
            "channel_kev": 6.40,
            "basis": "Deterministic iron recovery & mass balance estimate",
        },
        {
            "symbol": "C",
            "element": "Carbon (Dissolved / Graphite proxy)",
            "estimated_wt_pct": c_pct,
            "channel_kev": 0.28,
            "basis": "Thermal carburization correlation proxy (not LECO/OES measurement)",
        },
        {
            "symbol": "Si",
            "element": "Silicon (K-alpha 1.74 keV ref)",
            "estimated_wt_pct": si_pct,
            "channel_kev": 1.74,
            "basis": "Hearth temperature & top-pressure reduction proxy",
        },
        {
            "symbol": "Trace",
            "element": "Mn / S / P Nominal Balance",
            "estimated_wt_pct": trace_pct,
            "channel_kev": 5.90,
            "basis": "Nominal trace placeholder; individual gangue impurities unspecified",
        },
    ]


def build_slag_characteristics(
    specimen: Mapping[str, Any],
    experiment: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Summarize indicative slag mass, flux stoichiometry, and basicity provenance."""
    comp = dict(specimen.get("chemical_composition") or {})
    proc = dict(specimen.get("process_conditions") or {})
    slag_mass_kg = round(float(comp.get("estimated_slag_mass_kg", 0.0) or 0.0), 2)
    blast_temp_c = float(proc.get("hot_blast_temperature_c", 1150.0) or 1150.0)

    limestone_kg = 0.0
    dolomite_kg = 0.0
    if experiment is not None:
        cfg = dict(experiment.get("config") or {})
        for row in cfg.get("entries") or []:
            mat_id = str(row.get("material_id", ""))
            mass_kg = float(row.get("mass_kg", 0.0) or 0.0)
            if mat_id == "limestone":
                limestone_kg += mass_kg
            elif mat_id == "dolomite":
                dolomite_kg += mass_kg

    cao_from_limestone_kg = round(limestone_kg * _CACO3_TO_CAO_FACTOR, 2)
    has_flux = (limestone_kg + dolomite_kg) > 0.0
    if blast_temp_c >= 1200.0 and has_flux:
        fluidity_regime = "High Hearth Superheat / Fluid Slag Regime (Model Guide)"
    elif has_flux:
        fluidity_regime = "Standard Calcium-Silicate Slagging Window (Model Guide)"
    else:
        fluidity_regime = "Low / Unfluxed Burden (Check Acidic Gangue Viscosity)"

    return {
        "estimated_slag_mass_kg": slag_mass_kg,
        "limestone_charged_kg": round(limestone_kg, 2),
        "documented_cao_from_limestone_kg": cao_from_limestone_kg,
        "dolomite_charged_kg": round(dolomite_kg, 2),
        "dolomite_cao_mgo_status": "Unspecified (natural CaMg(CO3)2 quarry assay)" if dolomite_kg > 0 else "None charged",
        "basicity_b2_status": "Unspecified (ore SiO2/Al2O3 gangue fractions are unspecified in material catalog)",
        "indicative_fluidity_regime": fluidity_regime,
    }


def build_conceptual_microstructure_guide(specimen: Mapping[str, Any]) -> dict[str, Any]:
    """Provide educational phase/microstructure guide keyed strictly to physical regime."""
    product_id = str(specimen.get("product_id", "basic_pig_iron"))
    comp = dict(specimen.get("chemical_composition") or {})
    c_pct = float(comp.get("C_wt_pct", 4.1) or 4.1)
    si_pct = float(comp.get("Si_est_wt_pct", 0.75) or 0.75)

    if product_id == "partially_reduced_sponge_mass":
        primary = "Heterogeneous Fe / Wustite (FeO) / Unfluxed Oxide Regions"
        phases = [
            {"phase": "Reduced Metallic Iron (alpha-Fe)", "indicative_share_pct": 62, "morphology": "Porous sintered ligaments"},
            {"phase": "Residual Wustite / Iron Oxide", "indicative_share_pct": 24, "morphology": "Sub-melted dark core pockets"},
            {"phase": "Carburized Iron Carbide & Ash", "indicative_share_pct": 14, "morphology": "Dispersed boundary films"},
        ]
        summary = (
            "Low hot-blast thermal head limits complete crucible coalescence, leaving porous reduced iron "
            "mixed with unreduced wustite domains."
        )
    elif product_id in {"foundry_pig_iron", "ferrosilicon_enriched_melt"} or si_pct >= 0.95:
        primary = "Pearlitic-Ferritic Matrix with Graphitic Flake Networks"
        phases = [
            {"phase": "Lamellar Pearlite + Ferrite Matrix", "indicative_share_pct": 68, "morphology": "Eutectoid alpha-Fe/Fe3C bands"},
            {"phase": "Type-A Flake Graphite", "indicative_share_pct": 18, "morphology": "Si-stabilized interconnected flakes"},
            {"phase": "Cementite / Silico-Carbide Zones", "indicative_share_pct": 14, "morphology": "Interdendritic pockets"},
        ]
        summary = (
            f"Elevated dissolved silicon (~{si_pct:.2f}% est.) promotes carbon precipitation as flake graphite "
            "over white cementite during slow cast-house solidification."
        )
    elif product_id == "high_carbon_specular_iron" or c_pct >= 4.25:
        primary = "Hypereutectic Cementite (Fe3C) + Coarse Ledeburite Matrix"
        phases = [
            {"phase": "Primary / Eutectic Cementite (Fe3C)", "indicative_share_pct": 44, "morphology": "Reflective lath-like carbides"},
            {"phase": "Ledeburite / Transformed Pearlite", "indicative_share_pct": 44, "morphology": "Alternating eutectic colonies"},
            {"phase": "Kish Graphite Flakes", "indicative_share_pct": 12, "morphology": "Coarse excess-carbon precipitates"},
        ]
        summary = (
            f"High carburization (~{c_pct:.2f}% C est.) above iron-carbon eutectic promotes coarse graphite precipitation "
            "and bright ledeburitic fracture cleavage."
        )
    else:
        primary = "Eutectic Pearlite / Ledeburite Iron Matrix (Steelmaking Hot Metal)"
        phases = [
            {"phase": "Pearlite / Ferrite Transformed Matrix", "indicative_share_pct": 58, "morphology": "Fine lamellar eutectoid matrix"},
            {"phase": "Iron Carbide (Fe3C)", "indicative_share_pct": 28, "morphology": "Combined carbon plates"},
            {"phase": "Flake Graphite Inclusions", "indicative_share_pct": 14, "morphology": "Dispersed graphite lamellae"},
        ]
        summary = (
            "Representative blast furnace steelmaking pig iron solidified near ~4% C saturation prior to BOF decarburization."
        )

    return {
        "primary_constituent": primary,
        "microstructure_summary": summary,
        "conceptual_phases": phases,
        "is_empirical_measurement": False,
        "disclaimer": (
            "Conceptual educational metallurgy reference (SEM/optical guide only). No actual XRF, XRD, "
            "wet chemistry, or metallographic microscopy measurement has been performed."
        ),
    }


def _summarize_charge_feedstock(experiment: Mapping[str, Any] | None) -> list[dict[str, Any]]:
    if experiment is None:
        return []
    cfg = dict(experiment.get("config") or {})
    rows: list[dict[str, Any]] = []
    for entry in cfg.get("entries") or []:
        mat_id = str(entry.get("material_id", ""))
        spec = RAW_MATERIALS_BY_ID.get(mat_id)
        rows.append(
            {
                "material_id": mat_id,
                "name": spec.name if spec else mat_id,
                "formula": spec.chemical_formula if spec else "-",
                "mass_kg": round(float(entry.get("mass_kg", 0.0) or 0.0), 2),
                "iron_content_pct": f"{spec.iron_content_pct:.2f}%" if spec and spec.iron_content_pct is not None else "Unspecified",
            }
        )
    return rows


def analyze_specimen(
    specimen: Mapping[str, Any],
    *,
    experiment: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Assemble the Zone 04 Research Laboratory analytical dossier for one specimen."""
    comp = dict(specimen.get("chemical_composition") or {})
    proc = dict(specimen.get("process_conditions") or {})
    cat_key = str(specimen.get("product_category", "hot_metal"))

    return {
        "item_id": str(specimen.get("item_id", "")),
        "experiment_id": str(specimen.get("experiment_id", "")),
        "product_id": str(specimen.get("product_id", "")),
        "product_name": str(specimen.get("product_name", "")),
        "product_category": cat_key,
        "product_category_label": PRODUCT_CATEGORIES.get(cat_key, cat_key),
        "rarity": str(specimen.get("rarity", "Common")),
        "rarity_id": str(specimen.get("rarity_id", "common")),
        "product_mass_kg": round(float(specimen.get("product_mass_kg", 0.0) or 0.0), 2),
        "acquired_at": str(specimen.get("acquired_at") or ""),
        "fe_wt_pct": round(float(comp.get("Fe_wt_pct", 0.0) or 0.0), 2),
        "c_wt_pct": round(float(comp.get("C_wt_pct", 0.0) or 0.0), 2),
        "si_est_wt_pct": round(float(comp.get("Si_est_wt_pct", 0.0) or 0.0), 2),
        "xrf_simulated_profile": build_simulated_xrf_profile(specimen),
        "slag_characteristics": build_slag_characteristics(specimen, experiment=experiment),
        "microstructure_guide": build_conceptual_microstructure_guide(specimen),
        "experimental_conditions": proc,
        "charge_feedstock": _summarize_charge_feedstock(experiment),
        "research_notes": str(specimen.get("research_notes") or ""),
        "scientific_basis": str(comp.get("scientific_basis") or ""),
    }


__all__ = [
    "MAX_RESEARCH_NOTE_CHARS",
    "analyze_specimen",
    "build_conceptual_microstructure_guide",
    "build_simulated_xrf_profile",
    "build_slag_characteristics",
    "validate_research_notes",
]

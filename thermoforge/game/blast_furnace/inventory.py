"""Collectible metallurgical product archetypes, deterministic yield packaging, and collection summary.

Enforces strict scientific separation: product type, mass, Fe/C/Si composition, and slag
estimates depend SOLELY on configured furnace feed & process parameters (`process_summary`),
never on the collectible `RarityTierSpec`.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import re
from typing import Any, Mapping, Sequence

from thermoforge.game.blast_furnace.rarity import RARITY_TIERS, RarityRollResult

ITEM_ID_RE = re.compile(r"^ITM-\d{4}-\d{6}$")

PRODUCT_CATEGORIES: dict[str, str] = {
    "hot_metal": "Molten Hot Metal & Pig Iron",
    "alloyed_melt": "Silicon-Alloyed / High-Heat Melt",
    "direct_reduced_fraction": "Low-Temp Reduced Iron Fraction",
}


@dataclass(frozen=True)
class ProductArchetype:
    """Scientific classification template for blast furnace product outputs."""

    product_id: str
    name: str
    category: str
    metallurgical_role: str
    description: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


PRODUCT_CATALOG: tuple[ProductArchetype, ...] = (
    ProductArchetype(
        product_id="basic_pig_iron",
        name="Basic Steelmaking Pig Iron",
        category="hot_metal",
        metallurgical_role="Primary Basic Oxygen Furnace (BOF) Feedstock",
        description=(
            "Standard tapped hot metal produced within nominal blast-furnace operating windows "
            "with balanced carbon saturation and moderate silicon pickup."
        ),
    ),
    ProductArchetype(
        product_id="foundry_pig_iron",
        name="Foundry-Grade Pig Iron",
        category="hot_metal",
        metallurgical_role="Cast-House Remelt & Gray/Ductile Iron Feed",
        description=(
            "Elevated hearth temperature melt exhibiting higher dissolved silicon and fluid casting behavior."
        ),
    ),
    ProductArchetype(
        product_id="high_carbon_specular_iron",
        name="High-Carbon Specular Pig Iron",
        category="hot_metal",
        metallurgical_role="High-Reductant Carburized Iron Cast",
        description=(
            "Carbon-rich iron tapped under elevated reductant-to-ore charge ratios showing coarse graphite flakes."
        ),
    ),
    ProductArchetype(
        product_id="low_silicon_hot_metal",
        name="Low-Silicon Desulfurized Hot Metal",
        category="hot_metal",
        metallurgical_role="Low-Slag Refined Converter Hot Metal",
        description=(
            "Hot metal tapped under elevated furnace top pressure restraining SiO2 reduction in the hearth."
        ),
    ),
    ProductArchetype(
        product_id="ferrosilicon_enriched_melt",
        name="Ferro-Silicon Enriched Hot Melt",
        category="alloyed_melt",
        metallurgical_role="High-Thermal-Intensity Silicon-Bearing Melt",
        description=(
            "Produced under intense oxygen-enriched hot blast (>=1260 C and >=26% O2) accelerating silica reduction."
        ),
    ),
    ProductArchetype(
        product_id="partially_reduced_sponge_mass",
        name="Low-Heat Partially Reduced Iron Mass",
        category="direct_reduced_fraction",
        metallurgical_role="Sub-Melting Low-Blast Reduction Specimen",
        description=(
            "Formed when low hot-blast temperature (<820 C) limits complete hearth coalescence and slag separation."
        ),
    ),
)

PRODUCT_BY_ID: dict[str, ProductArchetype] = {p.product_id: p for p in PRODUCT_CATALOG}


def format_item_id(year: int, sequence_number: int) -> str:
    """Format canonical collectible item ID such as ITM-2026-000001."""
    if year < 2000 or year > 9999:
        raise ValueError(f"Invalid item year: {year}")
    if sequence_number < 1 or sequence_number > 999_999:
        raise ValueError(f"Item sequence out of bounds: {sequence_number}")
    return f"ITM-{year:04d}-{sequence_number:06d}"


def classify_product_from_process(
    config: Mapping[str, Any],
    process_summary: Mapping[str, Any],
) -> ProductArchetype:
    """Deterministically select product archetype strictly from furnace physics parameters.

    Never consults collectible rarity or RNG.
    """
    proc = dict(config.get("process_parameters") or {})
    charge = dict(config.get("charge_summary") or {})

    hot_blast_c = float(proc.get("hot_blast_temperature_c", 1150.0) or 1150.0)
    o2_pct = float(proc.get("oxygen_enrichment_pct", 23.0) or 23.0)
    pressure_bar = float(proc.get("furnace_pressure_bar", 2.5) or 2.5)
    reductant_ratio = float(charge.get("reducing_to_ore_ratio", 0.5) or 0.5)
    est_c_pct = float(process_summary.get("indicative_hot_metal_carbon_pct", 4.1) or 4.1)

    if hot_blast_c < 820.0:
        return PRODUCT_BY_ID["partially_reduced_sponge_mass"]
    if hot_blast_c >= 1260.0 and o2_pct >= 26.0:
        return PRODUCT_BY_ID["ferrosilicon_enriched_melt"]
    if pressure_bar >= 3.4 and hot_blast_c < 1220.0:
        return PRODUCT_BY_ID["low_silicon_hot_metal"]
    if reductant_ratio >= 0.58 or est_c_pct >= 4.25:
        return PRODUCT_BY_ID["high_carbon_specular_iron"]
    if hot_blast_c >= 1210.0:
        return PRODUCT_BY_ID["foundry_pig_iron"]
    return PRODUCT_BY_ID["basic_pig_iron"]


def compute_deterministic_composition(
    config: Mapping[str, Any],
    process_summary: Mapping[str, Any],
) -> dict[str, Any]:
    """Compute indicative deterministic elemental composition independent of rarity."""
    proc = dict(config.get("process_parameters") or {})
    hot_blast_c = float(proc.get("hot_blast_temperature_c", 1150.0) or 1150.0)
    o2_pct = float(proc.get("oxygen_enrichment_pct", 23.0) or 23.0)
    pressure_bar = float(proc.get("furnace_pressure_bar", 2.5) or 2.5)

    c_pct = float(process_summary.get("indicative_hot_metal_carbon_pct", 4.06) or 4.06)
    si_est = round(
        max(0.25, min(1.85, 0.55 + (hot_blast_c - 1100.0) * 0.0018 + (o2_pct - 21.0) * 0.04 - (pressure_bar - 2.5) * 0.12)),
        2,
    )
    mn_p_s_trace = 0.55
    fe_pct = round(max(85.0, min(97.0, 100.0 - c_pct - si_est - mn_p_s_trace)), 2)

    return {
        "Fe_wt_pct": fe_pct,
        "C_wt_pct": round(c_pct, 2),
        "Si_est_wt_pct": si_est,
        "Mn_S_P_trace_est_wt_pct": mn_p_s_trace,
        "estimated_slag_mass_kg": float(process_summary.get("estimated_slag_mass_kg", 0.0) or 0.0),
        "iron_recovery_efficiency_pct": float(process_summary.get("iron_recovery_efficiency_pct", 0.0) or 0.0),
        "scientific_basis": (
            "Estimated deterministically from charge stoichiometry and operating parameters; "
            "independent of collectible rarity and not an empirical wet-chemistry assay."
        ),
    }


def synthesize_collectible_product(
    *,
    item_id: str,
    owner_email: str,
    experiment: Mapping[str, Any],
    rarity_roll: RarityRollResult,
    acquired_at: str,
) -> dict[str, Any]:
    """Assemble an immutable collectible inventory record for a completed experiment."""
    config = dict(experiment.get("config") or {})
    summary = dict(experiment.get("process_summary") or {})
    charge = dict(config.get("charge_summary") or {})
    proc = dict(config.get("process_parameters") or {})

    archetype = classify_product_from_process(config, summary)
    composition = compute_deterministic_composition(config, summary)
    product_mass_kg = round(float(summary.get("estimated_hot_metal_mass_kg", 0.0) or 0.0), 2)

    process_conditions = {
        "hot_blast_temperature_c": float(proc.get("hot_blast_temperature_c", 1150.0) or 1150.0),
        "blast_volume_nm3_per_thm": float(proc.get("blast_volume_nm3_per_thm", 1150.0) or 1150.0),
        "oxygen_enrichment_pct": float(proc.get("oxygen_enrichment_pct", 23.0) or 23.0),
        "furnace_pressure_bar": float(proc.get("furnace_pressure_bar", 2.5) or 2.5),
        "burden_distribution": str(proc.get("burden_distribution", "layered_bell_chute")),
        "total_input_mass_kg": float(charge.get("total_mass_kg", summary.get("total_input_mass_kg", 0.0)) or 0.0),
        "iron_recovery_efficiency_pct": float(summary.get("iron_recovery_efficiency_pct", 0.0) or 0.0),
        "calculation_mode": str(summary.get("calculation_mode", "Deterministic Process Summary")),
        "metallurgical_role": archetype.metallurgical_role,
        "product_description": archetype.description,
    }

    return {
        "item_id": item_id,
        "experiment_id": str(experiment.get("experiment_id", "")),
        "owner_email": owner_email,
        "product_id": archetype.product_id,
        "product_name": archetype.name,
        "product_category": archetype.category,
        "rarity_id": rarity_roll.tier.rarity_id,
        "rarity": rarity_roll.tier.label,
        "rarity_roll": int(rarity_roll.roll_value),
        "product_mass_kg": product_mass_kg,
        "chemical_composition": composition,
        "process_conditions": process_conditions,
        "research_notes": "",
        "acquired_at": acquired_at,
    }


def filter_inventory_items(
    items: Sequence[Mapping[str, Any]],
    *,
    rarity_id: str | None = None,
    category: str | None = None,
) -> list[dict[str, Any]]:
    """Filter inventory records by rarity tier and/or product category."""
    clean_rarity = str(rarity_id or "").strip().lower()
    clean_cat = str(category or "").strip().lower()
    filtered: list[dict[str, Any]] = []
    for item in items:
        if clean_rarity and clean_rarity != "all":
            if str(item.get("rarity_id", "")).lower() != clean_rarity:
                continue
        if clean_cat and clean_cat != "all":
            if str(item.get("product_category", "")).lower() != clean_cat:
                continue
        filtered.append(dict(item))
    return filtered


def compute_discovery_statistics(items: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Summarize total items, mass smelted, unique archetypes, and rarity breakdown."""
    rarity_counts = {tier.rarity_id: 0 for tier in RARITY_TIERS}
    category_counts = {cat: 0 for cat in PRODUCT_CATEGORIES}
    unique_products: set[str] = set()
    total_mass_kg = 0.0
    highest_rank = 0
    rarest_label = "None"

    tier_rank_map = {t.rarity_id: (t.rank, t.label) for t in RARITY_TIERS}

    for item in items:
        r_id = str(item.get("rarity_id", "")).lower()
        if r_id in rarity_counts:
            rarity_counts[r_id] += 1
            rank, label = tier_rank_map[r_id]
            if rank > highest_rank:
                highest_rank = rank
                rarest_label = label
        cat = str(item.get("product_category", "")).lower()
        if cat in category_counts:
            category_counts[cat] += 1
        p_id = str(item.get("product_id", ""))
        if p_id:
            unique_products.add(p_id)
        total_mass_kg += float(item.get("product_mass_kg", 0.0) or 0.0)

    return {
        "total_items": len(items),
        "total_mass_kg": round(total_mass_kg, 2),
        "unique_product_types": len(unique_products),
        "total_product_archetypes": len(PRODUCT_CATALOG),
        "rarest_tier_discovered": rarest_label,
        "rarity_counts": rarity_counts,
        "category_counts": category_counts,
    }


__all__ = [
    "ITEM_ID_RE",
    "PRODUCT_BY_ID",
    "PRODUCT_CATALOG",
    "PRODUCT_CATEGORIES",
    "ProductArchetype",
    "classify_product_from_process",
    "compute_deterministic_composition",
    "compute_discovery_statistics",
    "filter_inventory_items",
    "format_item_id",
    "synthesize_collectible_product",
]

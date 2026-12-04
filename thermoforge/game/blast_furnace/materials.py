"""Structured ironmaking raw material catalog, yard inventory helpers, and charge validation."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math
from typing import Any, Mapping

from thermoforge.thermodynamics.stoichiometry import (
    ATOMIC_WEIGHTS_G_MOL,
    molar_mass_g_per_mol,
)

MAX_BATCH_MATERIAL_KG = 50_000.0
MAX_YARD_STOCK_KG = 250_000.0
COLLECT_INCREMENT_MAX_KG = 10_000.0

MATERIAL_CATEGORIES: dict[str, str] = {
    "iron_bearing": "Iron-Bearing Materials",
    "reducing_agent": "Reducing Agents",
    "flux": "Flux Materials",
}


class MaterialValidationError(ValueError):
    """Raised when a raw material selection or mass quantity is invalid."""


def _stoich_composition(formula: str, elements: tuple[str, ...], counts: tuple[float, ...]) -> dict[str, float]:
    """Compute exact theoretical elemental mass percentages via IUPAC atomic weights."""
    total_m = molar_mass_g_per_mol(formula)
    return {
        el: round((cnt * ATOMIC_WEIGHTS_G_MOL[el] / total_m) * 100.0, 2)
        for el, cnt in zip(elements, counts)
    }


@dataclass(frozen=True)
class RawMaterialSpec:
    """Immutable documented raw material specification for Yard & Charging Station."""

    material_id: str
    name: str
    chemical_formula: str
    category: str
    chemical_composition: dict[str, float] | None
    iron_content_pct: float | None
    purity_pct: float | None
    moisture_content_pct: float | None
    unit: str
    description: str
    provenance: str

    def format_composition_summary(self) -> str:
        if not self.chemical_composition:
            return "Unspecified"
        return ", ".join(f"{el}: {pct:.2f}%" for el, pct in self.chemical_composition.items())

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


RAW_MATERIAL_CATALOG: tuple[RawMaterialSpec, ...] = (
    # Iron-bearing materials (6)
    RawMaterialSpec(
        material_id="hematite",
        name="Hematite",
        chemical_formula="Fe2O3",
        category="iron_bearing",
        chemical_composition=_stoich_composition("Fe2O3", ("Fe", "O"), (2.0, 3.0)),
        iron_content_pct=round(
            (2.0 * ATOMIC_WEIGHTS_G_MOL["Fe"] / molar_mass_g_per_mol("Fe2O3")) * 100.0,
            2,
        ),
        purity_pct=None,
        moisture_content_pct=None,
        unit="kg",
        description="Ferric oxide primary iron ore mineral reduced stepwise toward magnetite, wustite, and metallic iron.",
        provenance="Ideal Fe2O3 stoichiometry from IUPAC atomic weights (thermoforge.thermodynamics.stoichiometry); ore gangue purity and moisture unspecified.",
    ),
    RawMaterialSpec(
        material_id="magnetite",
        name="Magnetite",
        chemical_formula="Fe3O4",
        category="iron_bearing",
        chemical_composition=_stoich_composition("Fe3O4", ("Fe", "O"), (3.0, 4.0)),
        iron_content_pct=round(
            (3.0 * ATOMIC_WEIGHTS_G_MOL["Fe"] / molar_mass_g_per_mol("Fe3O4")) * 100.0,
            2,
        ),
        purity_pct=None,
        moisture_content_pct=None,
        unit="kg",
        description="Dense mixed-valence iron oxide ore phase with higher stoichiometric Fe fraction than pure hematite.",
        provenance="Ideal Fe3O4 stoichiometry from IUPAC atomic weights (thermoforge.thermodynamics.stoichiometry); ore gangue purity and moisture unspecified.",
    ),
    RawMaterialSpec(
        material_id="goethite",
        name="Goethite",
        chemical_formula="FeO(OH)",
        category="iron_bearing",
        chemical_composition=_stoich_composition("FeOOH", ("Fe", "O", "H"), (1.0, 2.0, 1.0)),
        iron_content_pct=round(
            (ATOMIC_WEIGHTS_G_MOL["Fe"] / molar_mass_g_per_mol("FeOOH")) * 100.0,
            2,
        ),
        purity_pct=None,
        moisture_content_pct=None,
        unit="kg",
        description="Hydrated iron(III) oxyhydroxide mineral releasing combined water during upper-stack preheating.",
        provenance="Ideal FeO(OH) stoichiometry from IUPAC atomic weights; natural mineral purity and free moisture unspecified.",
    ),
    RawMaterialSpec(
        material_id="limonite",
        name="Limonite",
        chemical_formula="FeO(OH)·nH2O (variable mixture)",
        category="iron_bearing",
        chemical_composition=None,
        iron_content_pct=None,
        purity_pct=None,
        moisture_content_pct=None,
        unit="kg",
        description="Natural hydrated iron oxyhydroxide ore aggregate whose water of hydration and silica/alumina gangue vary by deposit.",
        provenance="Unspecified (variable natural ore mixture; exact Fe assay, purity, and hydration water depend on geological source).",
    ),
    RawMaterialSpec(
        material_id="iron_ore_sinter",
        name="Iron Ore Sinter",
        chemical_formula="Sintered Fe oxides + CaO-SiO2-Al2O3 matrix",
        category="iron_bearing",
        chemical_composition=None,
        iron_content_pct=None,
        purity_pct=None,
        moisture_content_pct=None,
        unit="kg",
        description="Fused porous blast furnace burden agglomerate produced from iron ore fines, flux fines, and coke breeze.",
        provenance="Unspecified (engineered agglomerate composition varies with sinter plant basicity and burden blend).",
    ),
    RawMaterialSpec(
        material_id="iron_ore_pellets",
        name="Iron Ore Pellets",
        chemical_formula="Indurated Fe2O3 + binder/gangue spheres",
        category="iron_bearing",
        chemical_composition=None,
        iron_content_pct=None,
        purity_pct=None,
        moisture_content_pct=None,
        unit="kg",
        description="Spherical heat-indurated iron ore spheres engineered for high bed permeability and uniform gas distribution.",
        provenance="Unspecified (commercial pellet Fe grade, silica gangue, and moisture vary by pelletizing plant).",
    ),
    # Reducing agents (4)
    RawMaterialSpec(
        material_id="metallurgical_coke",
        name="Metallurgical Coke",
        chemical_formula="C (carbon matrix + mineral ash)",
        category="reducing_agent",
        chemical_composition=None,
        iron_content_pct=None,
        purity_pct=None,
        moisture_content_pct=None,
        unit="kg",
        description="Carbonaceous structural fuel supplying process heat, CO reducing gas, and permeable bosh/deadman support.",
        provenance="Unspecified (fixed carbon, ash oxides, volatile matter, sulfur, and moisture vary by coking blend).",
    ),
    RawMaterialSpec(
        material_id="coal",
        name="Coal",
        chemical_formula="C-H-O-N-S (organic/mineral matrix)",
        category="reducing_agent",
        chemical_composition=None,
        iron_content_pct=None,
        purity_pct=None,
        moisture_content_pct=None,
        unit="kg",
        description="Raw solid fossil carbon feedstock containing variable fixed carbon, volatile organics, ash, and moisture.",
        provenance="Unspecified (proximate and ultimate composition vary strongly by coal rank and seam).",
    ),
    RawMaterialSpec(
        material_id="charcoal",
        name="Charcoal",
        chemical_formula="C (biogenic porous carbon)",
        category="reducing_agent",
        chemical_composition=None,
        iron_content_pct=None,
        purity_pct=None,
        moisture_content_pct=None,
        unit="kg",
        description="Biogenic carbonized wood reductant used in renewable/specialty ironmaking trials with low sulfur ash.",
        provenance="Unspecified (carbon purity, volatiles, and moisture vary with biomass feedstock and carbonization regime).",
    ),
    RawMaterialSpec(
        material_id="pci_coal",
        name="Pulverized Coal Injection Material",
        chemical_formula="Fine C-H-O-N-S coal blend",
        category="reducing_agent",
        chemical_composition=None,
        iron_content_pct=None,
        purity_pct=None,
        moisture_content_pct=None,
        unit="kg",
        description="Finely ground auxiliary coal injected through tuyere lances to partially replace lump metallurgical coke.",
        provenance="Unspecified (heating value, ash chemistry, oxygen content, and moisture depend on supplier assay).",
    ),
    # Flux materials (2)
    RawMaterialSpec(
        material_id="limestone",
        name="Limestone",
        chemical_formula="CaCO3",
        category="flux",
        chemical_composition=_stoich_composition("CaCO3", ("Ca", "C", "O"), (1.0, 1.0, 3.0)),
        iron_content_pct=None,
        purity_pct=None,
        moisture_content_pct=None,
        unit="kg",
        description="Calcitic flux decomposing endothermically to CaO to combine with acidic SiO2/Al2O3 gangue into fluid slag.",
        provenance="Ideal CaCO3 elemental split computed via IUPAC atomic weights; commercial quarry purity and moisture unspecified.",
    ),
    RawMaterialSpec(
        material_id="dolomite",
        name="Dolomite",
        chemical_formula="CaMg(CO3)2",
        category="flux",
        chemical_composition=None,
        iron_content_pct=None,
        purity_pct=None,
        moisture_content_pct=None,
        unit="kg",
        description="Double calcium-magnesium carbonate flux supplying both CaO and MgO to tailor slag viscosity and refractory protection.",
        provenance="Unspecified (ideal formula CaMg(CO3)2; commercial quarry Mg/Ca ratio, gangue, and moisture unspecified).",
    ),
)

RAW_MATERIALS_BY_ID: dict[str, RawMaterialSpec] = {
    spec.material_id: spec for spec in RAW_MATERIAL_CATALOG
}

DEFAULT_STARTER_YARD_STOCK: dict[str, float] = {
    "hematite": 2000.0,
    "magnetite": 1200.0,
    "goethite": 800.0,
    "limonite": 600.0,
    "iron_ore_sinter": 1500.0,
    "iron_ore_pellets": 1500.0,
    "metallurgical_coke": 1200.0,
    "coal": 500.0,
    "charcoal": 400.0,
    "pci_coal": 500.0,
    "limestone": 800.0,
    "dolomite": 500.0,
}


@dataclass(frozen=True)
class BatchMaterialEntry:
    """One validated material quantity allocated to a blast furnace experiment charge."""

    material_id: str
    mass_kg: float

    def __post_init__(self) -> None:
        if self.material_id not in RAW_MATERIALS_BY_ID:
            raise MaterialValidationError(f"Unknown material ID: {self.material_id!r}")
        validate_material_quantity(self.material_id, self.mass_kg, allow_zero=False)


def get_material_spec(material_id: str) -> RawMaterialSpec:
    """Look up a documented raw material specification by unique ID."""
    if material_id not in RAW_MATERIALS_BY_ID:
        raise KeyError(f"Unknown material ID: {material_id!r}")
    return RAW_MATERIALS_BY_ID[material_id]


def list_materials_by_category(category: str | None = None) -> tuple[RawMaterialSpec, ...]:
    """Return materials optionally filtered by category key."""
    if category is None:
        return RAW_MATERIAL_CATALOG
    if category not in MATERIAL_CATEGORIES:
        raise ValueError(f"Unknown material category: {category!r}")
    return tuple(spec for spec in RAW_MATERIAL_CATALOG if spec.category == category)


def validate_material_quantity(
    material_id: str,
    mass_kg: float,
    *,
    allow_zero: bool = True,
    max_mass_kg: float = MAX_BATCH_MATERIAL_KG,
) -> float:
    """Validate finite, non-negative raw material mass in kilograms."""
    if material_id not in RAW_MATERIALS_BY_ID:
        raise MaterialValidationError(f"Unknown material ID: {material_id!r}")
    if isinstance(mass_kg, bool) or not isinstance(mass_kg, (int, float)):
        raise MaterialValidationError(f"Quantity for {material_id!r} must be a real number in kg.")
    val = float(mass_kg)
    if not math.isfinite(val):
        raise MaterialValidationError(f"Quantity for {material_id!r} must be finite.")
    if allow_zero:
        if val < 0.0:
            raise MaterialValidationError(f"Quantity for {material_id!r} cannot be negative.")
    else:
        if val <= 0.0:
            raise MaterialValidationError(f"Quantity for {material_id!r} must be greater than 0 kg.")
    if val > max_mass_kg:
        raise MaterialValidationError(
            f"Quantity for {material_id!r} ({val:,.1f} kg) exceeds application cap ({max_mass_kg:,.1f} kg)."
        )
    return round(val, 4)


def parse_batch_entries(raw_entries: list[Mapping[str, Any]] | Mapping[str, float]) -> list[BatchMaterialEntry]:
    """Parse raw dict or list payload into normalized positive BatchMaterialEntry items."""
    merged: dict[str, float] = {}
    if isinstance(raw_entries, Mapping):
        items = [{"material_id": k, "mass_kg": v} for k, v in raw_entries.items()]
    else:
        items = list(raw_entries)

    for item in items:
        mat_id = str(item.get("material_id", "")).strip()
        if mat_id not in RAW_MATERIALS_BY_ID:
            raise MaterialValidationError(f"Unknown material ID: {mat_id!r}")
        mass = validate_material_quantity(mat_id, item.get("mass_kg", 0.0), allow_zero=True)
        if mass > 0.0:
            merged[mat_id] = round(merged.get(mat_id, 0.0) + mass, 4)

    result = [BatchMaterialEntry(material_id=mat_id, mass_kg=mass) for mat_id, mass in merged.items()]
    return result


def evaluate_charge_configuration(
    entries: list[BatchMaterialEntry] | list[Mapping[str, Any]] | Mapping[str, float],
    *,
    available_stock: Mapping[str, float] | None = None,
) -> dict[str, Any]:
    """Compute mass breakdowns, proportions, stoichiometric Fe basis, warnings, and errors."""
    if entries and isinstance(entries, list) and isinstance(entries[0], BatchMaterialEntry):
        parsed = list(entries)  # type: ignore[arg-type]
    else:
        parsed = parse_batch_entries(entries)  # type: ignore[arg-type]

    total_mass = sum(e.mass_kg for e in parsed)
    cat_totals = {cat: 0.0 for cat in MATERIAL_CATEGORIES}
    detailed: list[dict[str, Any]] = []
    known_stoich_fe_kg = 0.0
    unspecified_materials: list[str] = []
    errors: list[str] = []
    warnings: list[str] = []

    for entry in parsed:
        spec = RAW_MATERIALS_BY_ID[entry.material_id]
        cat_totals[spec.category] += entry.mass_kg
        share_pct = (entry.mass_kg / total_mass * 100.0) if total_mass > 0.0 else 0.0
        if spec.iron_content_pct is not None:
            known_stoich_fe_kg += entry.mass_kg * (spec.iron_content_pct / 100.0)
        else:
            unspecified_materials.append(spec.name)

        if available_stock is not None:
            yard_avail = float(available_stock.get(entry.material_id, 0.0))
            if entry.mass_kg > yard_avail + 1e-6:
                errors.append(
                    f"Insufficient Yard Stock for {spec.name}: requested {entry.mass_kg:,.1f} kg, "
                    f"available {yard_avail:,.1f} kg."
                )

        detailed.append(
            {
                "material_id": spec.material_id,
                "name": spec.name,
                "chemical_formula": spec.chemical_formula,
                "category": spec.category,
                "category_label": MATERIAL_CATEGORIES[spec.category],
                "mass_kg": round(entry.mass_kg, 3),
                "proportion_pct": round(share_pct, 2),
                "iron_content_pct": spec.iron_content_pct,
            }
        )

    iron_kg = cat_totals["iron_bearing"]
    red_kg = cat_totals["reducing_agent"]
    flux_kg = cat_totals["flux"]

    cat_shares = {
        cat: round((val / total_mass * 100.0), 2) if total_mass > 0.0 else 0.0
        for cat, val in cat_totals.items()
    }
    reducing_to_ore_ratio = (red_kg / iron_kg) if iron_kg > 0.0 else None
    flux_to_ore_ratio = (flux_kg / iron_kg) if iron_kg > 0.0 else None

    if total_mass <= 0.0 or not parsed:
        errors.append("Configure at least one positive material mass before staging an experiment.")
    if iron_kg <= 0.0:
        errors.append("At least one iron-bearing ore or agglomerate material is required.")
    if red_kg <= 0.0:
        errors.append("At least one carbonaceous reducing agent (coke, coal, charcoal, or PCI) is required.")

    if flux_kg <= 0.0 and total_mass > 0.0:
        warnings.append(
            "No flux material (limestone or dolomite) configured; acidic gangue slag basicity cannot be controlled."
        )
    if reducing_to_ore_ratio is not None:
        if reducing_to_ore_ratio < 0.22:
            warnings.append(
                f"Low reducing-agent-to-ore mass ratio ({reducing_to_ore_ratio:.2f}); furnace burden risks incomplete reduction or thermal deficit."
            )
        elif reducing_to_ore_ratio > 1.10:
            warnings.append(
                f"Excess reducing-agent-to-ore mass ratio ({reducing_to_ore_ratio:.2f}); permeability and fuel efficiency are degraded."
            )
    if unspecified_materials:
        warnings.append(
            "Selected feedstocks include variable/unspecified industrial assays ("
            + ", ".join(unspecified_materials)
            + "); exact Fe/ash impurities are explicitly marked Unspecified."
        )

    if errors:
        status = "invalid"
    elif warnings:
        status = "valid_with_warnings"
    else:
        status = "valid"

    return {
        "entries": detailed,
        "total_mass_kg": round(total_mass, 3),
        "category_totals_kg": {k: round(v, 3) for k, v in cat_totals.items()},
        "category_shares_pct": cat_shares,
        "reducing_to_ore_ratio": round(reducing_to_ore_ratio, 4) if reducing_to_ore_ratio is not None else None,
        "flux_to_ore_ratio": round(flux_to_ore_ratio, 4) if flux_to_ore_ratio is not None else None,
        "known_stoich_fe_kg": round(known_stoich_fe_kg, 3),
        "unspecified_materials": tuple(unspecified_materials),
        "errors": tuple(errors),
        "warnings": tuple(warnings),
        "validation_status": status,
        "is_valid": len(errors) == 0,
    }

"""Historical experiment tracking, collection cross-referencing, and research export helpers."""

from __future__ import annotations

import csv
import io
import json
from typing import Any, Mapping, Sequence

from thermoforge.game.blast_furnace.inventory import PRODUCT_CATALOG
from thermoforge.game.blast_furnace.materials import RAW_MATERIAL_CATALOG


def build_historical_archive(
    experiments: Sequence[Mapping[str, Any]],
    inventory_items: Sequence[Mapping[str, Any]],
    *,
    status_filter: str = "all",
    query: str = "",
) -> list[dict[str, Any]]:
    """Join per-user experiments with claimed specimen records and apply search/status filters."""
    items_by_exp: dict[str, Mapping[str, Any]] = {
        str(item.get("experiment_id", "")): item for item in inventory_items if item.get("experiment_id")
    }
    clean_status = str(status_filter or "all").strip().lower()
    clean_query = str(query or "").strip().lower()

    rows: list[dict[str, Any]] = []
    for exp in experiments:
        exp_id = str(exp.get("experiment_id", ""))
        status = str(exp.get("status", "configured")).lower()
        if clean_status != "all" and status != clean_status:
            continue

        cfg = dict(exp.get("config") or {})
        charge = dict(cfg.get("charge_summary") or {})
        proc = dict(cfg.get("process_parameters") or {})
        summary = dict(exp.get("process_summary") or {})
        entries = list(cfg.get("entries") or [])
        specimen = dict(items_by_exp[exp_id]) if exp_id in items_by_exp else None

        material_names = [
            f"{e.get('name', e.get('material_id', ''))} ({e.get('mass_kg', 0)} kg)"
            for e in entries
        ]

        if clean_query:
            haystack_parts = [
                exp_id,
                status,
                " ".join(str(e.get("material_id", "")) + " " + str(e.get("name", "")) for e in entries),
                str(proc.get("burden_distribution", "")),
            ]
            if specimen is not None:
                haystack_parts.extend(
                    [
                        str(specimen.get("item_id", "")),
                        str(specimen.get("product_name", "")),
                        str(specimen.get("rarity", "")),
                        str(specimen.get("research_notes", "")),
                    ]
                )
            if clean_query not in " ".join(haystack_parts).lower():
                continue

        comp = dict(specimen.get("chemical_composition") or {}) if specimen else {}
        rows.append(
            {
                "experiment_id": exp_id,
                "status": status,
                "created_at": str(exp.get("created_at") or ""),
                "started_at": str(exp.get("started_at") or ""),
                "ends_at": str(exp.get("ends_at") or ""),
                "completed_at": str(exp.get("completed_at") or ""),
                "claimed_at": str(exp.get("claimed_at") or ""),
                "total_input_mass_kg": float(charge.get("total_mass_kg", summary.get("total_input_mass_kg", 0.0)) or 0.0),
                "reductant_to_ore_ratio": charge.get("reducing_to_ore_ratio"),
                "hot_blast_temperature_c": float(proc.get("hot_blast_temperature_c", 1150.0) or 1150.0),
                "oxygen_enrichment_pct": float(proc.get("oxygen_enrichment_pct", 23.0) or 23.0),
                "furnace_pressure_bar": float(proc.get("furnace_pressure_bar", 2.5) or 2.5),
                "burden_distribution": str(proc.get("burden_distribution", "")),
                "materials_summary": ", ".join(material_names) if material_names else "-",
                "estimated_hot_metal_mass_kg": summary.get("estimated_hot_metal_mass_kg"),
                "estimated_slag_mass_kg": summary.get("estimated_slag_mass_kg"),
                "iron_recovery_efficiency_pct": summary.get("iron_recovery_efficiency_pct"),
                "calculation_mode": str(summary.get("calculation_mode") or "-"),
                "item_id": specimen["item_id"] if specimen else None,
                "product_name": specimen["product_name"] if specimen else None,
                "rarity": specimen["rarity"] if specimen else None,
                "fe_wt_pct": comp.get("Fe_wt_pct"),
                "c_wt_pct": comp.get("C_wt_pct"),
                "research_notes": specimen.get("research_notes", "") if specimen else "",
                "specimen": specimen,
                "experiment": dict(exp),
            }
        )
    return rows


def compute_archive_analytics(
    experiments: Sequence[Mapping[str, Any]],
    inventory_items: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Compute historical research campaign progress metrics across experiments & specimens."""
    status_counts = {"configured": 0, "running": 0, "completed": 0, "claimed": 0}
    materials_used: set[str] = set()
    total_input_kg = 0.0

    for exp in experiments:
        st = str(exp.get("status", "configured")).lower()
        if st in status_counts:
            status_counts[st] += 1
        cfg = dict(exp.get("config") or {})
        charge = dict(cfg.get("charge_summary") or {})
        total_input_kg += float(charge.get("total_mass_kg", 0.0) or 0.0)
        for entry in cfg.get("entries") or []:
            mat_id = str(entry.get("material_id", ""))
            if mat_id:
                materials_used.add(mat_id)

    annotated_notes_count = sum(
        1 for item in inventory_items if str(item.get("research_notes", "")).strip()
    )
    unique_products = {str(item.get("product_id", "")) for item in inventory_items if item.get("product_id")}

    return {
        "total_experiments": len(experiments),
        "status_counts": status_counts,
        "completed_or_claimed": status_counts["completed"] + status_counts["claimed"],
        "total_input_charged_kg": round(total_input_kg, 2),
        "materials_explored_count": len(materials_used),
        "total_catalog_materials": len(RAW_MATERIAL_CATALOG),
        "unique_products_count": len(unique_products),
        "total_product_archetypes": len(PRODUCT_CATALOG),
        "specimens_claimed_count": len(inventory_items),
        "annotated_specimens_count": annotated_notes_count,
    }


def export_archive_records_csv(archive_rows: Sequence[Mapping[str, Any]]) -> str:
    """Serialize joined historical experiment & specimen rows into RFC-4180 CSV."""
    output = io.StringIO()
    fieldnames = [
        "experiment_id",
        "status",
        "created_at",
        "started_at",
        "completed_at",
        "claimed_at",
        "total_input_mass_kg",
        "hot_blast_temperature_c",
        "oxygen_enrichment_pct",
        "furnace_pressure_bar",
        "materials_summary",
        "estimated_hot_metal_mass_kg",
        "estimated_slag_mass_kg",
        "iron_recovery_efficiency_pct",
        "item_id",
        "product_name",
        "rarity",
        "fe_wt_pct",
        "c_wt_pct",
        "research_notes",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    for row in archive_rows:
        writer.writerow({k: row.get(k, "") for k in fieldnames})
    return output.getvalue()


def export_archive_records_json(archive_rows: Sequence[Mapping[str, Any]]) -> str:
    """Serialize clean metadata-focused historical archive records to formatted JSON."""
    clean_rows = [
        {k: v for k, v in row.items() if k not in {"specimen", "experiment"}}
        for row in archive_rows
    ]
    return json.dumps(clean_rows, indent=2)


__all__ = [
    "build_historical_archive",
    "compute_archive_analytics",
    "export_archive_records_csv",
    "export_archive_records_json",
]

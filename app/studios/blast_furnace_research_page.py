"""Blast Furnace 3D interactive research simulator host page (Phases 1-5 Complete)."""

from __future__ import annotations

from html import escape
from typing import Any, Mapping

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app.ui.theme import apply_editorial_plotly_layout
from app.visualizations.blast_furnace_world import render_blast_furnace_world
from thermoforge.game.blast_furnace import (
    BURDEN_DISTRIBUTIONS,
    DEFAULT_RESEARCHER_PROFILE,
    DEFAULT_SMELTING_DURATION_SECONDS,
    FACILITY_INTERACTABLES,
    FACILITY_ZONES,
    MATERIAL_CATEGORIES,
    MAX_RESEARCH_NOTE_CHARS,
    PRODUCT_CATEGORIES,
    RARITY_SCALE,
    RARITY_TIERS,
    RAW_MATERIAL_CATALOG,
    BatchMaterialEntry,
    ExperimentValidationError,
    MaterialValidationError,
    ProcessParameters,
    ResearcherPose,
    SessionStateError,
    SmeltingSessionService,
    analyze_specimen,
    build_facility_equipment_registry,
    build_historical_archive,
    build_research_store,
    build_world_manifest,
    compute_archive_analytics,
    compute_discovery_statistics,
    evaluate_charge_configuration,
    export_archive_records_csv,
    export_archive_records_json,
    filter_inventory_items,
    get_rarity_tier,
    get_zone,
    list_materials_by_category,
    parse_batch_entries,
)
from thermoforge.game.blast_furnace.researcher import build_researcher_config


def _render_html(html_str: str) -> None:
    """Render clean HTML blocks without Markdown 4-space code-block triggers."""
    cleaned = "\n".join(line.strip() for line in html_str.strip().splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


_ZONE_BUTTON_LABELS: dict[str, str] = {
    "zone_01_raw_material_yard": "01 · Material Yard",
    "zone_02_charging_station": "02 · Charging",
    "zone_03_blast_furnace": "03 · Blast Furnace",
    "zone_04_research_lab": "04 · Research Lab",
    "zone_05_control_archive": "05 · Archive Desk",
}

_ZONE_STATION_DETAILS: dict[str, dict[str, str]] = {
    "zone_01_raw_material_yard": {
        "eyebrow": "ZONE 01 · MATERIAL STORAGE & COLLECTION",
        "title": "Raw Material Yard Terminal",
        "body": (
            "Inspect documented iron-bearing ores, carbonaceous reducing agents, and carbonate fluxes, "
            "review chemical provenance vs Unspecified fields, and collect material batches into your personal Yard Inventory."
        ),
        "scope": "Phase 2 Active · Structured Material Catalog & Yard Storage",
    },
    "zone_02_charging_station": {
        "eyebrow": "ZONE 02 · BURDEN PREPARATION & BATCHING",
        "title": "Charging Station Weigh-Hopper Console",
        "body": (
            "Configure iron ore, reducing agent, and flux masses from your Yard Inventory, tune hot-blast process settings, "
            "inspect proportions and warnings, and stage a unique BF-YYYY-NNNNNN experiment configuration."
        ),
        "scope": "Phase 2 Active · Burden Configuration & Experiment Preparation",
    },
    "zone_03_blast_furnace": {
        "eyebrow": "ZONE 03 · COUNTER-CURRENT IRONMAKING REACTOR",
        "title": "Blast Furnace Cast-House Control Lectern",
        "body": (
            "Ignite staged BF-YYYY-NNNNNN batches, track the real-time 60-minute five-stage smelting cycle "
            "(Charging, Preheating, Reduction, Melting, Tapping), and collect tapped metallurgical specimens upon completion."
        ),
        "scope": "Phase 4 Active · 5-Stage Smelting, Specimen Recovery & Rarity Roll",
    },
    "zone_04_research_lab": {
        "eyebrow": "ZONE 04 · ANALYTICAL METALLURGY PAVILION",
        "title": "Research Laboratory Inspection Bench",
        "body": (
            "Inspect obtained specimens in depth: model-estimated Fe/C/Si composition, simulated XRF breakdown, "
            "slag characteristics, conceptual microstructure guide, and persistent laboratory research notes."
        ),
        "scope": "Phase 5 Active · Specimen Inspection, Conceptual Guides & Lab Journal",
    },
    "zone_05_control_archive": {
        "eyebrow": "ZONE 05 · OPERATIONS TELEMETRY & ARCHIVE",
        "title": "Control & Archive Center Desk",
        "body": (
            "Central facility operations desk displaying active smelting progress, completed specimen claims, "
            "rarity collection vault, historical experiment archive, and CSV/JSON research export."
        ),
        "scope": "Phase 5 Active · Collection Vault, Historical Experiments & Export",
    },
}


def _fmt_pct_or_unspecified(value: float | None) -> str:
    return f"{value:.2f}%" if value is not None else "Unspecified"


def _sync_charge_backing_state(owner_email: str, store) -> None:
    """Ensure non-widget backing dicts and widget defaults stay isolated per owner."""
    if st.session_state.get("_bf_charge_active_owner") != owner_email:
        for key in list(st.session_state.keys()):
            if key.startswith(
                (
                    "bf_charge_qty_",
                    "bf_proc_",
                    "bf_collect_qty_",
                    "bf_sim_last_",
                    "bf_zone03_",
                    "bf_smelt_",
                    "bf_inv_",
                    "bf_last_claimed",
                    "bf_lab_",
                    "bf_arch_",
                )
            ):
                del st.session_state[key]
        st.session_state["bf_sim_active_zone_id"] = "zone_03_blast_furnace"
        st.session_state["bf_sim_teleport_zone_id"] = "zone_03_blast_furnace"
        st.session_state["bf_sim_last_interact_seq"] = 0

        draft = store.get_charging_draft(owner_email)
        draft_map: dict[str, float] = {}
        for row in draft.get("entries", []):
            if isinstance(row, dict) and "material_id" in row:
                draft_map[str(row["material_id"])] = float(row.get("mass_kg", 0.0) or 0.0)

        st.session_state["bf_charge_values"] = {
            spec.material_id: draft_map.get(spec.material_id, 0.0)
            for spec in RAW_MATERIAL_CATALOG
        }
        proc = draft.get("process_parameters") or {}
        defaults = ProcessParameters().to_dict()
        burden_default = str(proc.get("burden_distribution", defaults["burden_distribution"]))
        if burden_default not in BURDEN_DISTRIBUTIONS:
            burden_default = "layered_bell_chute"
        st.session_state["bf_proc_values"] = {
            "hot_blast_c": float(proc.get("hot_blast_temperature_c", defaults["hot_blast_temperature_c"])),
            "blast_vol": float(proc.get("blast_volume_nm3_per_thm", defaults["blast_volume_nm3_per_thm"])),
            "o2_pct": float(proc.get("oxygen_enrichment_pct", defaults["oxygen_enrichment_pct"])),
            "pressure": float(proc.get("furnace_pressure_bar", defaults["furnace_pressure_bar"])),
            "burden": burden_default,
        }
        st.session_state["_bf_charge_active_owner"] = owner_email

    charge_vals: dict[str, float] = st.session_state.setdefault(
        "bf_charge_values",
        {spec.material_id: 0.0 for spec in RAW_MATERIAL_CATALOG},
    )
    proc_vals: dict[str, Any] = st.session_state.setdefault(
        "bf_proc_values",
        {
            "hot_blast_c": 1150.0,
            "blast_vol": 1150.0,
            "o2_pct": 23.0,
            "pressure": 2.5,
            "burden": "layered_bell_chute",
        },
    )

    # Restore unmounted widget keys cleanly when returning to Zone 02
    for spec in RAW_MATERIAL_CATALOG:
        wkey = f"bf_charge_qty_{spec.material_id}"
        if wkey not in st.session_state:
            st.session_state[wkey] = float(charge_vals.get(spec.material_id, 0.0))
    for pkey in ("hot_blast_c", "blast_vol", "o2_pct", "pressure", "burden"):
        wkey = f"bf_proc_{pkey}"
        if wkey not in st.session_state:
            st.session_state[wkey] = proc_vals[pkey]


def _sync_charge_widget_to_backing(material_id: str) -> None:
    backing = st.session_state.setdefault("bf_charge_values", {})
    backing[material_id] = float(st.session_state.get(f"bf_charge_qty_{material_id}", 0.0) or 0.0)


def _sync_proc_widget_to_backing(field_key: str) -> None:
    backing = st.session_state.setdefault("bf_proc_values", {})
    backing[field_key] = st.session_state.get(f"bf_proc_{field_key}")


def _cb_collect_material(store, owner_email: str, material_id: str, material_name: str) -> None:
    qty = float(st.session_state.get(f"bf_collect_qty_{material_id}", 250.0) or 0.0)
    try:
        store.collect_material(owner_email, material_id, qty)
        st.session_state["bf_yard_notice"] = (
            "success",
            f"Collected {qty:,.1f} kg of {material_name} into Yard Inventory.",
        )
    except (MaterialValidationError, Exception) as exc:
        st.session_state["bf_yard_notice"] = ("error", str(exc))


def _cb_load_reference_batch(yard_stock: dict[str, float]) -> None:
    ref_amounts = {
        "hematite": 900.0,
        "iron_ore_pellets": 300.0,
        "metallurgical_coke": 420.0,
        "limestone": 180.0,
    }
    backing = st.session_state.setdefault("bf_charge_values", {})
    for spec in RAW_MATERIAL_CATALOG:
        qty = min(ref_amounts.get(spec.material_id, 0.0), float(yard_stock.get(spec.material_id, 0.0)))
        backing[spec.material_id] = qty
        st.session_state[f"bf_charge_qty_{spec.material_id}"] = qty


def _cb_clear_charge_batch() -> None:
    backing = st.session_state.setdefault("bf_charge_values", {})
    for spec in RAW_MATERIAL_CATALOG:
        backing[spec.material_id] = 0.0
        st.session_state[f"bf_charge_qty_{spec.material_id}"] = 0.0


def _cb_jump_to_zone(zone_id: str) -> None:
    st.session_state["bf_sim_active_zone_id"] = zone_id
    st.session_state["bf_sim_teleport_zone_id"] = zone_id
    st.session_state["bf_sim_teleport_seq"] = int(st.session_state.get("bf_sim_teleport_seq", 0)) + 1


def _cb_save_charging_draft(store, owner_email: str) -> None:
    charge_vals = st.session_state.get("bf_charge_values", {})
    proc_vals = st.session_state.get("bf_proc_values", {})
    raw_payload = [
        {"material_id": spec.material_id, "mass_kg": float(charge_vals.get(spec.material_id, 0.0) or 0.0)}
        for spec in RAW_MATERIAL_CATALOG
    ]
    proc_params = ProcessParameters(
        hot_blast_temperature_c=float(proc_vals.get("hot_blast_c", 1150.0)),
        blast_volume_nm3_per_thm=float(proc_vals.get("blast_vol", 1150.0)),
        oxygen_enrichment_pct=float(proc_vals.get("o2_pct", 23.0)),
        furnace_pressure_bar=float(proc_vals.get("pressure", 2.5)),
        burden_distribution=str(proc_vals.get("burden", "layered_bell_chute")),
    )
    store.save_charging_draft(owner_email, raw_payload, proc_params.to_dict())
    st.session_state["bf_charge_notice"] = (
        "info",
        "Charging draft saved persistently to your researcher workspace.",
    )


def _cb_stage_experiment(store, owner_email: str) -> None:
    charge_vals = st.session_state.get("bf_charge_values", {})
    proc_vals = st.session_state.get("bf_proc_values", {})
    raw_payload = [
        {"material_id": spec.material_id, "mass_kg": float(charge_vals.get(spec.material_id, 0.0) or 0.0)}
        for spec in RAW_MATERIAL_CATALOG
    ]
    proc_params = ProcessParameters(
        hot_blast_temperature_c=float(proc_vals.get("hot_blast_c", 1150.0)),
        blast_volume_nm3_per_thm=float(proc_vals.get("blast_vol", 1150.0)),
        oxygen_enrichment_pct=float(proc_vals.get("o2_pct", 23.0)),
        furnace_pressure_bar=float(proc_vals.get("pressure", 2.5)),
        burden_distribution=str(proc_vals.get("burden", "layered_bell_chute")),
    )
    try:
        parsed_entries: list[BatchMaterialEntry] = parse_batch_entries(raw_payload)
        created = store.create_experiment_configuration(
            owner_email,
            entries=parsed_entries,
            process_parameters=proc_params,
            deduct_yard_stock=True,
        )
        store.save_charging_draft(owner_email, [], proc_params.to_dict())
        _cb_clear_charge_batch()
        st.session_state["bf_charge_notice"] = (
            "success",
            f"Experiment {created.experiment_id} staged ({created.charge_summary['total_mass_kg']:,.1f} kg reserved from Yard Inventory).",
        )
    except (ExperimentValidationError, MaterialValidationError, Exception) as exc:
        st.session_state["bf_charge_notice"] = ("error", str(exc))


def _cb_ignite_smelting_run(session_service: SmeltingSessionService, owner_email: str) -> None:
    """Start a server-authoritative 60-minute smelting cycle for the chosen staged batch."""
    selected_exp = str(st.session_state.get("bf_zone03_selected_exp", "") or "").strip()
    if not selected_exp:
        st.session_state["bf_smelt_notice"] = (
            "error",
            "Select a staged experiment configuration first in Zone 03.",
        )
        return
    try:
        started = session_service.start_experiment_session(
            owner_email,
            selected_exp,
            duration_seconds=DEFAULT_SMELTING_DURATION_SECONDS,
        )
        st.session_state["bf_smelt_notice"] = (
            "success",
            f"Blast Furnace 01 ignited for {started['experiment_id']} "
            f"(60-minute cycle ends at {started['ends_at']}).",
        )
    except (SessionStateError, ExperimentValidationError, Exception) as exc:
        st.session_state["bf_smelt_notice"] = ("error", str(exc))


def _cb_claim_completed_experiment(
    session_service: SmeltingSessionService,
    owner_email: str,
    experiment_id: str,
) -> None:
    """Atomically claim a completed experiment once, rolling CSPRNG rarity server-side."""
    try:
        claimed = session_service.claim_completed_experiment(owner_email, experiment_id)
        st.session_state["bf_last_claimed_item"] = claimed
        st.session_state["bf_smelt_notice"] = (
            "success",
            f"Specimen {claimed['item_id']} archived from {claimed['experiment_id']}: "
            f"{claimed['rarity']} {claimed['product_name']} ({claimed['product_mass_kg']:,.1f} kg).",
        )
    except (SessionStateError, ExperimentValidationError, Exception) as exc:
        st.session_state["bf_smelt_notice"] = ("error", str(exc))


def _cb_dismiss_discovery_reveal() -> None:
    st.session_state.pop("bf_last_claimed_item", None)


def _cb_save_specimen_notes(store, owner_email: str, item_id: str) -> None:
    """Persist researcher laboratory notes cleanly for a single specimen."""
    note_key = f"bf_lab_notes_{item_id}"
    raw_notes = str(st.session_state.get(note_key, "") or "")
    try:
        updated = store.update_specimen_notes(owner_email, item_id, raw_notes)
        st.session_state[note_key] = updated.get("research_notes", "")
        st.session_state["bf_lab_notice"] = (
            "success",
            f"Research laboratory notes saved persistently for specimen {updated['item_id']}.",
        )
    except (SessionStateError, ExperimentValidationError, Exception) as exc:
        st.session_state["bf_lab_notice"] = ("error", str(exc))


def _render_zone_01_yard(store, owner_email: str, yard_stock: dict[str, float]) -> None:
    """Render Raw Material Yard catalog browser and collection workbench."""
    st.markdown('<div class="tf-section-bar">Zone 01 · Raw Material Storage &amp; Collection</div>', unsafe_allow_html=True)

    notice = st.session_state.pop("bf_yard_notice", None)
    if isinstance(notice, tuple):
        kind, msg = notice
        if kind == "success":
            st.success(msg)
        else:
            st.error(msg)

    cat_options = ["all", "iron_bearing", "reducing_agent", "flux"]
    cat_labels = {
        "all": "All Materials (12)",
        "iron_bearing": "Iron-Bearing (6)",
        "reducing_agent": "Reducing Agents (4)",
        "flux": "Fluxes (2)",
    }
    selected_cat = st.radio(
        "Filter Material Category",
        options=cat_options,
        format_func=lambda k: cat_labels[k],
        horizontal=True,
        key="bf_yard_category_filter",
    )

    specs = list_materials_by_category(None if selected_cat == "all" else selected_cat)
    cols = st.columns(2, gap="medium")
    for idx, spec in enumerate(specs):
        avail_kg = float(yard_stock.get(spec.material_id, 0.0))
        with cols[idx % 2]:
            _render_html(
                f"""
                <div class="tf-mat-card">
                    <div class="tf-mat-head">
                        <div>
                            <span class="tf-eyebrow">{escape(MATERIAL_CATEGORIES[spec.category])}</span>
                            <h4 class="tf-mat-name">{escape(spec.name)}</h4>
                            <div class="tf-mat-formula">{escape(spec.chemical_formula)}</div>
                        </div>
                        <div class="tf-mat-stock-pill">
                            <span>Yard Stock</span>
                            <strong>{avail_kg:,.1f} {escape(spec.unit)}</strong>
                        </div>
                    </div>
                    <p class="tf-mat-desc">{escape(spec.description)}</p>
                    <div class="tf-mat-prop-grid">
                        <div><span>ID</span><code>{escape(spec.material_id)}</code></div>
                        <div><span>Fe Content</span><strong>{escape(_fmt_pct_or_unspecified(spec.iron_content_pct))}</strong></div>
                        <div><span>Purity</span><strong>{escape(_fmt_pct_or_unspecified(spec.purity_pct))}</strong></div>
                        <div><span>Moisture</span><strong>{escape(_fmt_pct_or_unspecified(spec.moisture_content_pct))}</strong></div>
                    </div>
                    <div class="tf-mat-comp"><strong>Composition:</strong> {escape(spec.format_composition_summary())}</div>
                    <div class="tf-mat-prov"><strong>Provenance:</strong> {escape(spec.provenance)}</div>
                </div>
                """
            )
            act_c1, act_c2 = st.columns([1.2, 1.0], gap="small")
            with act_c1:
                collect_kg = st.number_input(
                    "Collect (kg)",
                    min_value=10.0,
                    max_value=5000.0,
                    value=250.0,
                    step=50.0,
                    key=f"bf_collect_qty_{spec.material_id}",
                    label_visibility="collapsed",
                )
            with act_c2:
                st.button(
                    f"Collect +{collect_kg:.0f} kg",
                    key=f"bf_collect_btn_{spec.material_id}",
                    on_click=_cb_collect_material,
                    args=(store, owner_email, spec.material_id, spec.name),
                    width="stretch",
                )


def _render_zone_02_charging(store, owner_email: str, yard_stock: dict[str, float]) -> None:
    """Render Charging Station material allocation, ratio inspector, and experiment stager."""
    st.markdown('<div class="tf-section-bar">Zone 02 · Burden Batch Configuration &amp; Validation</div>', unsafe_allow_html=True)
    st.caption(
        "Material Yard Inventory (storage) is isolated from Experiment Batch Input below. "
        "Values entered here are preserved verbatim without silent modification."
    )

    notice = st.session_state.pop("bf_charge_notice", None)
    if isinstance(notice, tuple):
        kind, msg = notice
        if kind == "success":
            st.success(msg)
        elif kind == "error":
            st.error(msg)
        else:
            st.info(msg)

    preset_c1, preset_c2, preset_c3 = st.columns([1.2, 1.0, 1.4], gap="small")
    with preset_c1:
        st.button(
            "Load Reference Trial Batch",
            key="bf_charge_load_ref",
            on_click=_cb_load_reference_batch,
            args=(yard_stock,),
            width="stretch",
        )
    with preset_c2:
        st.button(
            "Clear Batch Inputs",
            key="bf_charge_clear_all",
            on_click=_cb_clear_charge_batch,
            width="stretch",
        )
    with preset_c3:
        st.caption(f"Persistence Backend: `{store.backend_name.upper()}` (Per-User Isolated)")

    for cat_key, cat_title in MATERIAL_CATEGORIES.items():
        st.markdown(f"**{cat_title}**")
        cat_specs = list_materials_by_category(cat_key)
        cat_cols = st.columns(2, gap="small")
        for idx, spec in enumerate(cat_specs):
            avail = float(yard_stock.get(spec.material_id, 0.0))
            with cat_cols[idx % 2]:
                st.number_input(
                    f"{spec.name} [{spec.chemical_formula}] · Stock: {avail:,.1f} kg",
                    min_value=0.0,
                    max_value=50_000.0,
                    step=25.0,
                    key=f"bf_charge_qty_{spec.material_id}",
                    on_change=_sync_charge_widget_to_backing,
                    args=(spec.material_id,),
                )

    st.markdown("**Operating Process Parameters**")
    p1, p2, p3, p4, p5 = st.columns(5, gap="small")
    with p1:
        hot_blast_c = st.number_input(
            "Hot Blast (°C)",
            min_value=600.0,
            max_value=1400.0,
            step=25.0,
            key="bf_proc_hot_blast_c",
            on_change=_sync_proc_widget_to_backing,
            args=("hot_blast_c",),
        )
    with p2:
        blast_vol = st.number_input(
            "Blast Vol (Nm3/tHM)",
            min_value=700.0,
            max_value=1800.0,
            step=25.0,
            key="bf_proc_blast_vol",
            on_change=_sync_proc_widget_to_backing,
            args=("blast_vol",),
        )
    with p3:
        o2_pct = st.number_input(
            "O2 Enrichment (%)",
            min_value=20.5,
            max_value=36.0,
            step=0.5,
            key="bf_proc_o2_pct",
            on_change=_sync_proc_widget_to_backing,
            args=("o2_pct",),
        )
    with p4:
        pressure_bar = st.number_input(
            "Pressure (bar)",
            min_value=1.0,
            max_value=5.0,
            step=0.1,
            key="bf_proc_pressure",
            on_change=_sync_proc_widget_to_backing,
            args=("pressure",),
        )
    with p5:
        burden_mode = st.selectbox(
            "Burden Distribution",
            options=list(BURDEN_DISTRIBUTIONS.keys()),
            format_func=lambda k: k.replace("_", " ").title(),
            key="bf_proc_burden",
            on_change=_sync_proc_widget_to_backing,
            args=("burden",),
        )

    raw_payload = [
        {
            "material_id": spec.material_id,
            "mass_kg": float(st.session_state.get(f"bf_charge_qty_{spec.material_id}", 0.0) or 0.0),
        }
        for spec in RAW_MATERIAL_CATALOG
    ]
    charge_eval = evaluate_charge_configuration(raw_payload, available_stock=yard_stock)

    proc_params = ProcessParameters(
        hot_blast_temperature_c=float(hot_blast_c),
        blast_volume_nm3_per_thm=float(blast_vol),
        oxygen_enrichment_pct=float(o2_pct),
        furnace_pressure_bar=float(pressure_bar),
        burden_distribution=str(burden_mode),
    )
    proc_warnings: tuple[str, ...] = ()
    proc_error: str | None = None
    try:
        proc_warnings = proc_params.validate()
    except ExperimentValidationError as exc:
        proc_error = str(exc)

    total_mass = float(charge_eval["total_mass_kg"])
    shares = charge_eval["category_shares_pct"]
    coke_ratio = charge_eval["reducing_to_ore_ratio"]
    ratio_display = f"{coke_ratio:.3f}" if coke_ratio is not None else "N/A"

    m1, m2, m3, m4, m5 = st.columns(5, gap="small")
    m1.metric("Total Input Mass", f"{total_mass:,.1f} kg")
    m2.metric("Iron-Bearing Share", f"{shares['iron_bearing']:.1f}%")
    m3.metric("Reductant Share", f"{shares['reducing_agent']:.1f}%")
    m4.metric("Flux Share", f"{shares['flux']:.1f}%")
    m5.metric("Reductant / Ore", ratio_display)

    if charge_eval["entries"]:
        df = pd.DataFrame(
            [
                {
                    "Material": item["name"],
                    "Formula": item["chemical_formula"],
                    "Category": item["category_label"],
                    "Mass (kg)": item["mass_kg"],
                    "Proportion (%)": item["proportion_pct"],
                    "Known Fe Grade": _fmt_pct_or_unspecified(item["iron_content_pct"]),
                }
                for item in charge_eval["entries"]
            ]
        )
        st.dataframe(df, width="stretch", hide_index=True)

    all_errors = list(charge_eval["errors"])
    if proc_error:
        all_errors.append(proc_error)
    all_warnings = list(dict.fromkeys([*charge_eval["warnings"], *proc_warnings]))

    if all_errors:
        st.error("Validation Blocked: " + " | ".join(all_errors))
    elif all_warnings:
        st.warning("Configuration Warnings: " + " | ".join(all_warnings))
    else:
        st.success("Charge Configuration Valid: Material ratios and operating bounds verified.")

    btn_c1, btn_c2 = st.columns(2, gap="medium")
    with btn_c1:
        st.button(
            "Save Charging Draft",
            key="bf_save_draft_btn",
            on_click=_cb_save_charging_draft,
            args=(store, owner_email),
            width="stretch",
        )
    with btn_c2:
        stage_disabled = bool(all_errors)
        st.button(
            "Stage Experiment Configuration",
            key="bf_stage_exp_btn",
            type="primary",
            disabled=stage_disabled,
            on_click=_cb_stage_experiment,
            args=(store, owner_email),
            width="stretch",
        )


def _render_process_summary_panel(experiment: dict[str, Any]) -> None:
    """Render deterministic process calculations and explicit domain assumptions."""
    summary = experiment.get("process_summary") or {}
    if not summary:
        return
    exp_id = str(experiment.get("experiment_id", ""))
    st.markdown(
        f'<div class="tf-section-bar">Process Engineering Summary · {escape(exp_id)}</div>',
        unsafe_allow_html=True,
    )
    st.caption(f"Calculation Path: {summary.get('calculation_mode', 'Deterministic Process Summary')}")

    p1, p2, p3, p4, p5 = st.columns(5, gap="small")
    p1.metric("Est. Hot Metal", f"{float(summary.get('estimated_hot_metal_mass_kg', 0.0)):,.1f} kg")
    p2.metric("Est. Slag Output", f"{float(summary.get('estimated_slag_mass_kg', 0.0)):,.1f} kg")
    p3.metric("Fe Recovery Index", f"{float(summary.get('iron_recovery_efficiency_pct', 0.0)):.1f}%")
    p4.metric("Eff. Reductant Rate", f"{float(summary.get('effective_reductant_rate_kg_per_thm', 0.0)):,.1f} kg/tHM")
    p5.metric("Indicative C Grade", f"{float(summary.get('indicative_hot_metal_carbon_pct', 4.2)):.2f}%")

    assumptions = list(summary.get("assumptions") or [])
    if assumptions:
        with st.expander("Engineering Model Scope, Balance Metrics & Assumptions", expanded=False):
            for note in assumptions:
                st.write(f"- {note}")
            op_calc = summary.get("operating_calculated") or {}
            bal_metrics = summary.get("balance_metrics") or {}
            if op_calc:
                st.caption("Operating Scenario Metrics: " + ", ".join(f"{k}={v}" for k, v in op_calc.items()))
            if bal_metrics:
                st.caption("Furnace Balance Metrics: " + ", ".join(f"{k}={v}" for k, v in bal_metrics.items()))


@st.fragment(run_every="5s")
def _render_live_smelting_fragment(
    session_service: SmeltingSessionService,
    owner_email: str,
    active_exp_id: str,
) -> None:
    """Server-authoritative 5-second telemetry panel for the active smelting cycle."""
    live = session_service.get_experiment_snapshot(owner_email, active_exp_id)
    if live is None:
        return
    exp = live["experiment"]
    snap = live["snapshot"]
    stage = snap["stage"]

    prev_stage_code = st.session_state.get("bf_smelt_last_rendered_stage")
    if snap["is_completed"]:
        st.session_state["bf_smelt_notice"] = (
            "success",
            f"Experiment {active_exp_id} completed its 60-minute smelting cycle (Stage 5 Tapping complete; ready for Phase 4 product claim).",
        )
        st.session_state.pop("bf_smelt_last_rendered_stage", None)
        st.rerun()
        return

    if prev_stage_code is not None and prev_stage_code != stage["code"]:
        st.session_state["bf_smelt_last_rendered_stage"] = stage["code"]
        st.rerun()
        return
    st.session_state["bf_smelt_last_rendered_stage"] = stage["code"]

    _render_html(
        f"""
        <div class="tf-sim-terminal-card">
            <div class="tf-eyebrow">LIVE SMELTING CYCLE · SERVER UTC SYNCHRONIZED</div>
            <h3 class="tf-sim-terminal-title">{escape(active_exp_id)} · {escape(stage["title"])}</h3>
            <p class="tf-sim-terminal-body">
                <strong>Active Focus:</strong> {escape(stage["process_focus"])}<br/>
                {escape(stage["zone_description"])}
            </p>
            <div class="tf-sim-terminal-meta">
                <span>Started (UTC): <code>{escape(str(exp.get("started_at") or "-"))}</code></span>
                <span>Target End (UTC): <code>{escape(str(exp.get("ends_at") or "-"))}</code></span>
                <span>Cycle Length: <code>{int(snap["duration_seconds"])} s (60 min)</code></span>
            </div>
        </div>
        """
    )

    t1, t2, t3, t4, t5 = st.columns(5, gap="small")
    t1.metric("Active Stage", f"Stage {stage['index']} / 5")
    t2.metric("Progress", f"{snap['progress_pct']:.1f}%")
    t3.metric("Elapsed Time", snap["elapsed_mmss"])
    t4.metric("Remaining Time", snap["remaining_mmss"])
    t5.metric("Indicative Temp", f"{snap['indicative_temperature_c']:,.1f} °C")

    st.progress(
        float(snap["progress_fraction"]),
        text=f"{stage['title']} · {snap['progress_pct']:.1f}% ({snap['remaining_mmss']} remaining)",
    )

    stage_cards_html = []
    for item in snap["stage_timeline"]:
        state_cls = item["state"]
        state_lbl = "ACTIVE" if state_cls == "active" else ("COMPLETE" if state_cls == "completed" else "QUEUED")
        stage_cards_html.append(
            f'<div class="tf-stage-pill {state_cls}">'
            f'<div class="tf-stage-pill-top"><span>STAGE {item["index"]}</span><span>{escape(item["range_label"])}</span></div>'
            f'<div class="tf-stage-pill-title">{escape(item["code"])}</div>'
            f'<div class="tf-stage-pill-state">{state_lbl}</div>'
            f'</div>'
        )
    _render_html(f'<div class="tf-stage-grid">{"".join(stage_cards_html)}</div>')

    c_note, c_btn = st.columns([3.0, 1.0], gap="small")
    with c_note:
        st.caption(
            "Authoritative timer runs against server UTC timestamps. Closing or refreshing the browser resumes automatically. "
            "60-minute cycle duration is an operational simulator cadence rather than literal industrial residence time."
        )
    with c_btn:
        st.button("Sync Server Clock", key="bf_zone03_sync_btn", width="stretch")


def _render_experiments_ledger(experiments: list[dict[str, Any]], heading: str, context_note: str) -> None:
    """Render table of configured, running, and completed BF-YYYY-NNNNNN experiments."""
    st.markdown(f'<div class="tf-section-bar">{escape(heading)}</div>', unsafe_allow_html=True)
    if not experiments:
        st.info(context_note)
        return
    rows = []
    for exp in experiments:
        cfg = exp.get("config") or {}
        charge = cfg.get("charge_summary") or {}
        proc = cfg.get("process_parameters") or {}
        summary = exp.get("process_summary") or {}
        status = str(exp["status"]).lower()
        status_label = {
            "configured": "CONFIGURED (Ready)",
            "running": "RUNNING (Active Cycle)",
            "completed": "COMPLETED (Ready Phase 4)",
            "claimed": "CLAIMED",
        }.get(status, status.upper())
        hot_metal = summary.get("estimated_hot_metal_mass_kg")
        rows.append(
            {
                "Experiment ID": exp["experiment_id"],
                "Status": status_label,
                "Input Mass (kg)": charge.get("total_mass_kg", 0.0),
                "Blast Temp (°C)": proc.get("hot_blast_temperature_c", 1150.0),
                "Est. Hot Metal (kg)": f"{float(hot_metal):,.1f}" if hot_metal is not None else "-",
                "Started (UTC)": exp.get("started_at") or "-",
                "Target End / Completed (UTC)": exp.get("completed_at") or exp.get("ends_at") or "-",
            }
        )
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)


def _render_discovery_reveal(item: dict[str, Any]) -> None:
    """Render editorial metallurgical discovery card for a newly claimed specimen."""
    tier = get_rarity_tier(str(item.get("rarity_id", "common")))
    comp = item.get("chemical_composition") or {}
    is_secret = tier.rarity_id == "secret"
    card_cls = "tf-discovery-card secret-reveal" if is_secret else "tf-discovery-card"
    seal_strip = (
        '<div class="tf-secret-seal-strip">SPECIAL ARCHIVAL DISCOVERY · 1-IN-100,000,000 CRUCIBLE SEAL</div>'
        if is_secret
        else ""
    )
    _render_html(
        f"""
        <div class="{card_cls}" style="--tf-specimen-accent: {tier.accent_hex};">
            {seal_strip}
            <div class="tf-specimen-head">
                <div>
                    <div class="tf-eyebrow">NEWLY RECOVERED METALLURGICAL SPECIMEN · {escape(str(item["item_id"]))}</div>
                    <h3 class="tf-sim-terminal-title">{escape(str(item["product_name"]))}</h3>
                    <p class="tf-sim-terminal-body">{escape(tier.summary_note)}</p>
                </div>
                <span class="tf-rarity-badge" style="background: {tier.badge_bg}; border: 1px solid {tier.badge_border}; color: {tier.accent_hex};">
                    {escape(tier.label.upper())} · {escape(tier.odds_label)}
                </span>
            </div>
            <div class="tf-mat-prop-grid">
                <div><span>Product Mass</span><strong>{float(item.get("product_mass_kg", 0.0)):,.2f} kg</strong></div>
                <div><span>Fe / C / Si (Est.)</span><strong>{float(comp.get("Fe_wt_pct", 0.0)):.2f}% / {float(comp.get("C_wt_pct", 0.0)):.2f}% / {float(comp.get("Si_est_wt_pct", 0.0)):.2f}%</strong></div>
                <div><span>Source Run</span><code>{escape(str(item.get("experiment_id", "")))}</code></div>
                <div><span>Audit Outcome #</span><code>{int(item.get("rarity_roll", 0)):,} / {RARITY_SCALE - 1:,}</code></div>
            </div>
            <div class="tf-mat-prov"><strong>Scientific Independence:</strong> {escape(str(comp.get("scientific_basis", "")))}</div>
        </div>
        """
    )
    st.button(
        "Acknowledge Specimen Discovery",
        key="bf_dismiss_reveal_btn",
        on_click=_cb_dismiss_discovery_reveal,
    )


def _render_claim_console(
    session_service: SmeltingSessionService,
    owner_email: str,
    unclaimed_completed: list[dict[str, Any]],
) -> None:
    """Render one-time specimen claim buttons for completed experiments."""
    if not unclaimed_completed:
        return
    st.markdown(
        '<div class="tf-section-bar">Sample Recovery · Completed Tapping Runs Ready to Claim</div>',
        unsafe_allow_html=True,
    )
    for exp in unclaimed_completed:
        exp_id = str(exp["experiment_id"])
        summary = exp.get("process_summary") or {}
        hot_metal = float(summary.get("estimated_hot_metal_mass_kg", 0.0) or 0.0)
        slag_kg = float(summary.get("estimated_slag_mass_kg", 0.0) or 0.0)
        c1, c2 = st.columns([2.2, 1.0], gap="medium")
        with c1:
            _render_html(
                f"""
                <div class="tf-sim-terminal-card">
                    <div class="tf-eyebrow">COMPLETED CYCLE · READY FOR SPECIMEN RECOVERY</div>
                    <h4 class="tf-mat-name">{escape(exp_id)} · Stage 5 Tapping Complete</h4>
                    <div class="tf-sim-terminal-meta">
                        <span>Completed (UTC): <code>{escape(str(exp.get("completed_at") or "-"))}</code></span>
                        <span>Est. Hot Metal: <strong>{hot_metal:,.1f} kg</strong></span>
                        <span>Est. Slag: <strong>{slag_kg:,.1f} kg</strong></span>
                    </div>
                </div>
                """
            )
        with c2:
            st.button(
                f"Collect Tapped Specimen ({exp_id})",
                key=f"bf_claim_btn_{exp_id}",
                type="primary",
                on_click=_cb_claim_completed_experiment,
                args=(session_service, owner_email, exp_id),
                width="stretch",
            )


def _render_collection_vault(inventory_items: list[dict[str, Any]]) -> None:
    """Render persistent researcher inventory, rarity discovery stats, filters, and details."""
    st.markdown(
        '<div class="tf-section-bar">Zone 05 · Persistent Specimen Collection &amp; Discovery Archive</div>',
        unsafe_allow_html=True,
    )
    stats = compute_discovery_statistics(inventory_items)
    k1, k2, k3, k4 = st.columns(4, gap="small")
    k1.metric("Specimens Collected", f"{stats['total_items']}")
    k2.metric("Total Hot Metal Smelted", f"{stats['total_mass_kg']:,.1f} kg")
    k3.metric("Archetypes Discovered", f"{stats['unique_product_types']} / {stats['total_product_archetypes']}")
    k4.metric("Rarest Tier Found", stats["rarest_tier_discovered"])

    with st.expander("Rarity Odds & Discovery Ledger (100,000,000 Outcome Space)", expanded=False):
        tier_rows = [
            {
                "Rarity Tier": tier.label,
                "Integer Allocation": f"{tier.allocation:,}",
                "Probability": f"{tier.probability_pct:.6f}%",
                "Collected": stats["rarity_counts"].get(tier.rarity_id, 0),
            }
            for tier in RARITY_TIERS
        ]
        st.dataframe(pd.DataFrame(tier_rows), width="stretch", hide_index=True)

    if not inventory_items:
        st.info(
            "No metallurgical specimens collected yet. Complete a 60-minute smelting cycle in Zone 03 and click "
            "'Collect Tapped Specimen' to archive your first cast."
        )
        return

    f1, f2 = st.columns(2, gap="medium")
    rarity_options = ["all", *[tier.rarity_id for tier in RARITY_TIERS]]
    rarity_labels = {"all": "All Rarities", **{tier.rarity_id: tier.label for tier in RARITY_TIERS}}
    cat_options = ["all", *PRODUCT_CATEGORIES.keys()]
    cat_labels = {"all": "All Product Categories", **PRODUCT_CATEGORIES}

    with f1:
        selected_rarity = st.selectbox(
            "Filter by Rarity",
            options=rarity_options,
            format_func=lambda k: rarity_labels.get(k, k),
            key="bf_inv_filter_rarity",
        )
    with f2:
        selected_cat = st.selectbox(
            "Filter by Material Category",
            options=cat_options,
            format_func=lambda k: cat_labels.get(k, k),
            key="bf_inv_filter_category",
        )

    visible_items = filter_inventory_items(
        inventory_items,
        rarity_id=selected_rarity,
        category=selected_cat,
    )
    if not visible_items:
        st.warning("No specimens match the selected rarity/category filter.")
        return

    cols = st.columns(2, gap="medium")
    for idx, item in enumerate(visible_items):
        tier = get_rarity_tier(str(item.get("rarity_id", "common")))
        comp = item.get("chemical_composition") or {}
        cat_label = PRODUCT_CATEGORIES.get(str(item.get("product_category", "")), str(item.get("product_category", "")))
        with cols[idx % 2]:
            _render_html(
                f"""
                <div class="tf-specimen-card" style="--tf-specimen-accent: {tier.accent_hex};">
                    <div class="tf-specimen-head">
                        <div>
                            <div class="tf-eyebrow">{escape(cat_label)}</div>
                            <h4 class="tf-mat-name">{escape(str(item["product_name"]))}</h4>
                            <div class="tf-mat-formula">{escape(str(item["item_id"]))} · From {escape(str(item["experiment_id"]))}</div>
                        </div>
                        <span class="tf-rarity-badge" style="background: {tier.badge_bg}; border: 1px solid {tier.badge_border}; color: {tier.accent_hex};">
                            {escape(tier.label)}
                        </span>
                    </div>
                    <div class="tf-mat-prop-grid">
                        <div><span>Product Mass</span><strong>{float(item.get("product_mass_kg", 0.0)):,.2f} kg</strong></div>
                        <div><span>Fe Content</span><strong>{float(comp.get("Fe_wt_pct", 0.0)):.2f}%</strong></div>
                        <div><span>Carbon (Est.)</span><strong>{float(comp.get("C_wt_pct", 0.0)):.2f}%</strong></div>
                        <div><span>Acquired</span><code>{escape(str(item.get("acquired_at") or "-")[:16].replace("T", " "))}Z</code></div>
                    </div>
                </div>
                """
            )

    inspect_options = [str(item["item_id"]) for item in visible_items]
    lookup = {str(item["item_id"]): item for item in visible_items}
    selected_id = st.selectbox(
        "Inspect Detailed Specimen Record",
        options=inspect_options,
        format_func=lambda iid: f"{iid} · {lookup[iid]['rarity']} {lookup[iid]['product_name']}",
        key="bf_inv_inspect_select",
    )
    detail = lookup[selected_id]
    d_comp = detail.get("chemical_composition") or {}
    d_proc = detail.get("process_conditions") or {}
    with st.expander(f"Specimen Record · {selected_id}", expanded=True):
        c_left, c_right = st.columns(2, gap="medium")
        with c_left:
            st.markdown(f"**Product:** {detail['product_name']} (`{detail['product_id']}`)")
            st.markdown(f"**Rarity:** {detail['rarity']} (Outcome `{detail['rarity_roll']:,} / {RARITY_SCALE - 1:,}`)")
            st.markdown(f"**Product Mass:** {float(detail['product_mass_kg']):,.2f} kg")
            st.markdown(
                f"**Composition (Est.):** Fe {float(d_comp.get('Fe_wt_pct', 0.0)):.2f}%, "
                f"C {float(d_comp.get('C_wt_pct', 0.0)):.2f}%, "
                f"Si {float(d_comp.get('Si_est_wt_pct', 0.0)):.2f}%, "
                f"Slag {float(d_comp.get('estimated_slag_mass_kg', 0.0)):,.1f} kg"
            )
        with c_right:
            st.markdown(f"**Originating Experiment:** `{detail['experiment_id']}`")
            st.markdown(f"**Acquired (UTC):** `{detail['acquired_at']}`")
            st.markdown(
                f"**Blast Settings:** {float(d_proc.get('hot_blast_temperature_c', 1150.0)):.0f} °C, "
                f"{float(d_proc.get('oxygen_enrichment_pct', 23.0)):.1f}% O2, "
                f"{float(d_proc.get('furnace_pressure_bar', 2.5)):.1f} bar"
            )
            st.markdown(f"**Role:** {d_proc.get('metallurgical_role', 'Blast furnace product')}")
        st.caption(str(d_comp.get("scientific_basis", "")))


def _render_zone_03_furnace_operations(
    session_service: SmeltingSessionService,
    owner_email: str,
    experiments: list[dict[str, Any]],
    active_experiment: dict[str, Any] | None,
    configured_experiments: list[dict[str, Any]],
    completed_experiments: list[dict[str, Any]],
    unclaimed_completed: list[dict[str, Any]],
) -> None:
    """Render Zone 03 furnace ignition controls, live 5-stage telemetry, claims, and ledger."""
    st.markdown('<div class="tf-section-bar">Zone 03 · Blast Furnace Smelting Control</div>', unsafe_allow_html=True)

    notice = st.session_state.pop("bf_smelt_notice", None)
    if isinstance(notice, tuple):
        kind, msg = notice
        if kind == "success":
            st.success(msg)
        else:
            st.error(msg)

    reveal_item = st.session_state.get("bf_last_claimed_item")
    if isinstance(reveal_item, dict):
        _render_discovery_reveal(reveal_item)

    if unclaimed_completed:
        _render_claim_console(session_service, owner_email, unclaimed_completed)

    if active_experiment is not None:
        _render_live_smelting_fragment(session_service, owner_email, active_experiment["experiment_id"])
    elif not unclaimed_completed:
        st.info(
            "Blast Furnace 01 is currently in Standby. Select a staged BF-YYYY-NNNNNN configuration below "
            "to ignite a real-time 60-minute smelting cycle."
        )

    st.markdown('<div class="tf-section-bar">Staged Batch Ignition Console</div>', unsafe_allow_html=True)
    if not configured_experiments:
        st.caption("No 'CONFIGURED' batches ready to ignite. Visit Zone 02 (Charging Station) to prepare an experiment.")
    else:
        cfg_options = [exp["experiment_id"] for exp in configured_experiments]
        if st.session_state.get("bf_zone03_selected_exp") not in cfg_options:
            st.session_state["bf_zone03_selected_exp"] = cfg_options[0]

        cfg_lookup = {exp["experiment_id"]: exp for exp in configured_experiments}
        ig1, ig2 = st.columns([2.2, 1.0], gap="medium")
        with ig1:
            st.selectbox(
                "Select Staged Configuration to Smelt",
                options=cfg_options,
                key="bf_zone03_selected_exp",
                format_func=lambda eid: (
                    f"{eid} · {(cfg_lookup[eid].get('config') or {}).get('charge_summary', {}).get('total_mass_kg', 0.0):,.1f} kg "
                    f"@ {(cfg_lookup[eid].get('config') or {}).get('process_parameters', {}).get('hot_blast_temperature_c', 1150.0):.0f} °C"
                ),
            )
        with ig2:
            ignite_disabled = active_experiment is not None
            st.button(
                "Ignite 60-Minute Smelting Run",
                key="bf_zone03_ignite_btn",
                type="primary",
                disabled=ignite_disabled,
                on_click=_cb_ignite_smelting_run,
                args=(session_service, owner_email),
                width="stretch",
            )
        if active_experiment is not None:
            st.caption(
                f"Single-furnace lock active: wait for {active_experiment['experiment_id']} to complete before igniting another batch."
            )

    summary_target = active_experiment or (completed_experiments[0] if completed_experiments else None)
    if summary_target is not None:
        _render_process_summary_panel(summary_target)

    _render_experiments_ledger(
        experiments,
        "Zone 03 · Facility Smelting Queue & Run Ledger",
        "No batch configurations staged yet. Visit Zone 02 (Charging Station) to prepare an experiment ID (BF-YYYY-NNNNNN).",
    )


def render_blast_furnace_research_page(
    *,
    researcher_name: str = "Researcher",
    owner_email: str = "",
    secrets: Mapping[str, Any] | Any | None = None,
) -> None:
    """Render the interactive third-person facility, Yards, Charging, Smelting, and Collection Vault."""
    resolved_email = owner_email.strip().lower() if owner_email and "@" in owner_email else "guest@thermoforge.local"
    store = build_research_store(secrets=secrets)
    session_service = SmeltingSessionService(store)
    _sync_charge_backing_state(resolved_email, store)
    yard_stock = store.get_yard_stock(resolved_email)
    session_state = session_service.sync_user_sessions(resolved_email, limit=25)
    experiments = session_state["experiments"]
    active_experiment = session_state["active_experiment"]
    configured_experiments = session_state["configured_experiments"]
    completed_experiments = session_state["completed_experiments"]
    unclaimed_completed = session_state["unclaimed_completed_experiments"]
    newly_completed = session_state["newly_completed"]
    inventory_items = store.list_inventory_items(resolved_email, limit=100)

    if newly_completed and not st.session_state.get("bf_smelt_notice"):
        done_ids = ", ".join(item["experiment_id"] for item in newly_completed)
        st.session_state["bf_smelt_notice"] = (
            "success",
            f"60-minute smelting cycle finished for {done_ids} (Stage 5 Tapping complete; claim specimen below).",
        )

    st.session_state.setdefault("bf_sim_active_zone_id", "zone_03_blast_furnace")
    st.session_state.setdefault("bf_sim_teleport_zone_id", "zone_03_blast_furnace")
    st.session_state.setdefault("bf_sim_teleport_seq", 0)
    st.session_state.setdefault("bf_sim_last_interact_seq", 0)
    st.session_state.setdefault("bf_sim_last_interact", None)

    world_manifest = build_world_manifest()
    researcher_payload = build_researcher_config(
        display_name=researcher_name,
        pose=ResearcherPose(),
        profile=DEFAULT_RESEARCHER_PROFILE,
    )

    world_result = render_blast_furnace_world(
        world_data={
            "world": world_manifest,
            "researcher": researcher_payload,
            "teleport_zone_id": st.session_state["bf_sim_teleport_zone_id"],
            "teleport_seq": int(st.session_state["bf_sim_teleport_seq"]),
            "smelting_visual": session_state["display_visual"],
        },
        key="tf_bf_research_world_3d",
        height=680,
    )

    interact_payload = getattr(world_result, "interact", None)
    if isinstance(interact_payload, dict):
        seq = int(interact_payload.get("seq", 0) or 0)
        if seq > int(st.session_state["bf_sim_last_interact_seq"]):
            st.session_state["bf_sim_last_interact_seq"] = seq
            st.session_state["bf_sim_last_interact"] = interact_payload
            zone_id = str(interact_payload.get("zone_id", ""))
            if zone_id in _ZONE_STATION_DETAILS:
                st.session_state["bf_sim_active_zone_id"] = zone_id

    st.markdown(
        '<div class="tf-section-bar">Facility Zones &amp; Interactive Station Terminals</div>',
        unsafe_allow_html=True,
    )

    zcols = st.columns(5, gap="small")
    active_zone_id = str(st.session_state.get("bf_sim_active_zone_id", "zone_03_blast_furnace"))
    for idx, zone in enumerate(FACILITY_ZONES):
        with zcols[idx]:
            is_selected = zone.zone_id == active_zone_id
            st.button(
                _ZONE_BUTTON_LABELS.get(zone.zone_id, zone.name),
                key=f"bf_sim_jump_{zone.zone_id}",
                type="primary" if is_selected else "secondary",
                on_click=_cb_jump_to_zone,
                args=(zone.zone_id,),
                width="stretch",
            )

    selected_zone = get_zone(active_zone_id)
    station_meta = _ZONE_STATION_DETAILS[selected_zone.zone_id]
    interactable = next(
        (item for item in FACILITY_INTERACTABLES if item.zone_id == selected_zone.zone_id),
        None,
    )

    last_interact = st.session_state.get("bf_sim_last_interact")
    interact_banner_html = ""
    if isinstance(last_interact, dict) and last_interact.get("zone_id") == selected_zone.zone_id:
        pose = last_interact.get("pose") or {}
        px = pose.get("x", 0.0)
        pz = pose.get("z", 0.0)
        interact_banner_html = (
            f'<div class="tf-sim-terminal-ping">'
            f'Interactive signal received: <strong>{escape(str(last_interact.get("prompt_text", "[E] INTERACT")))}</strong> '
            f'at ({px}, {pz})'
            f'</div>'
        )

    prompt_code = escape(interactable.prompt_text if interactable else "[E] INTERACT")
    reach_text = f"{interactable.interact_radius_m:.1f} m" if interactable else "3.2 m"

    left_card, right_card = st.columns([1.45, 1.0], gap="medium")
    with left_card:
        _render_html(
            f"""
            <div class="tf-sim-terminal-card">
                <div class="tf-eyebrow">{escape(station_meta["eyebrow"])}</div>
                <h3 class="tf-sim-terminal-title">{escape(station_meta["title"])}</h3>
                <p class="tf-sim-terminal-body">{escape(station_meta["body"])}</p>
                {interact_banner_html}
                <div class="tf-sim-terminal-meta">
                    <span>Prompt: <code>{prompt_code}</code></span>
                    <span>Reach: <code>{reach_text}</code></span>
                    <span>Status: <strong>{escape(station_meta["scope"])}</strong></span>
                </div>
            </div>
            """
        )

    with right_card:
        eq_registry = build_facility_equipment_registry()
        furnace = eq_registry.get("blast_furnace")
        total_yard_kg = sum(yard_stock.values())
        active_label = active_experiment["experiment_id"] if active_experiment is not None else "Standby"
        spec_lines = "".join(
            f'<div class="tf-sim-spec-row"><span>{escape(s.key)}</span><code>{s.value} {escape(s.unit)}</code></div>'
            for s in furnace.specifications
        )
        _render_html(
            f"""
            <div class="tf-sim-terminal-card">
                <div class="tf-eyebrow">EQUIPMENT REGISTRY &amp; RESEARCHER TELEMETRY</div>
                <h3 class="tf-sim-terminal-title">{escape(furnace.metadata.name)}</h3>
                <p class="tf-sim-terminal-body">
                    Operator: <strong>{escape(researcher_name)}</strong> · Yard: <strong>{total_yard_kg:,.1f} kg</strong> · Furnace: <strong>{escape(active_label)}</strong> · Specimens: <strong>{len(inventory_items)}</strong>
                </p>
                <div class="tf-sim-spec-list">
                    {spec_lines}
                </div>
            </div>
            """
        )

    if selected_zone.zone_id == "zone_01_raw_material_yard":
        _render_zone_01_yard(store, resolved_email, yard_stock)
    elif selected_zone.zone_id == "zone_02_charging_station":
        _render_zone_02_charging(store, resolved_email, yard_stock)
    elif selected_zone.zone_id == "zone_03_blast_furnace":
        _render_zone_03_furnace_operations(
            session_service,
            resolved_email,
            experiments,
            active_experiment,
            configured_experiments,
            completed_experiments,
            unclaimed_completed,
        )
    elif selected_zone.zone_id == "zone_04_research_lab":
        _render_zone_04_laboratory(store, resolved_email, inventory_items)
    elif selected_zone.zone_id == "zone_05_control_archive":
        reveal_item = st.session_state.get("bf_last_claimed_item")
        if isinstance(reveal_item, dict):
            _render_discovery_reveal(reveal_item)
        if unclaimed_completed:
            _render_claim_console(session_service, resolved_email, unclaimed_completed)
        if active_experiment is not None:
            _render_live_smelting_fragment(session_service, resolved_email, active_experiment["experiment_id"])
        elif completed_experiments:
            _render_process_summary_panel(completed_experiments[0])
        _render_collection_vault(inventory_items)
        _render_zone_05_historical_archive(experiments, inventory_items)
        _render_experiments_ledger(
            experiments,
            "Zone 05 · Control & Archive Operations Ledger",
            "Control & Archive Center ready. Stage and ignite an experiment in Zones 02-03 to track runs here.",
        )


def _render_zone_04_laboratory(
    store,
    owner_email: str,
    inventory_items: list[dict[str, Any]],
) -> None:
    """Render Research Laboratory chemical profile, conceptual guides, slag metrics, and notes."""
    st.markdown(
        '<div class="tf-section-bar">Zone 04 · Research Laboratory Specimen Workbench</div>',
        unsafe_allow_html=True,
    )

    notice = st.session_state.pop("bf_lab_notice", None)
    if isinstance(notice, tuple):
        kind, msg = notice
        if kind == "success":
            st.success(msg)
        else:
            st.error(msg)

    if not inventory_items:
        st.info(
            "Laboratory bench empty. Complete a 60-minute smelting cycle in Zone 03 and claim your first specimen "
            "to inspect simulated composition, slag characteristics, conceptual microstructure, and research notes."
        )
        return

    item_options = [str(item["item_id"]) for item in inventory_items]
    lookup = {str(item["item_id"]): item for item in inventory_items}
    if st.session_state.get("bf_lab_selected_item") not in item_options:
        st.session_state["bf_lab_selected_item"] = item_options[0]

    selected_id = st.selectbox(
        "Select Specimen for Laboratory Inspection",
        options=item_options,
        format_func=lambda iid: f"{iid} · {lookup[iid]['rarity']} {lookup[iid]['product_name']} (From {lookup[iid]['experiment_id']})",
        key="bf_lab_selected_item",
    )
    specimen = lookup[selected_id]
    origin_exp = store.get_experiment(owner_email, str(specimen["experiment_id"]))
    dossier = analyze_specimen(specimen, experiment=origin_exp)
    tier = get_rarity_tier(dossier["rarity_id"])
    slag = dossier["slag_characteristics"]
    guide = dossier["microstructure_guide"]
    proc = dossier["experimental_conditions"]

    _render_html(
        f"""
        <div class="tf-specimen-card" style="--tf-specimen-accent: {tier.accent_hex};">
            <div class="tf-specimen-head">
                <div>
                    <div class="tf-eyebrow">ANALYTICAL DOSSIER · {escape(dossier["item_id"])} · SOURCE {escape(dossier["experiment_id"])}</div>
                    <h3 class="tf-sim-terminal-title">{escape(dossier["product_name"])}</h3>
                    <p class="tf-sim-terminal-body">
                        {escape(dossier["product_category_label"])} · Acquired <code>{escape(dossier["acquired_at"])}</code>
                    </p>
                </div>
                <span class="tf-rarity-badge" style="background: {tier.badge_bg}; border: 1px solid {tier.badge_border}; color: {tier.accent_hex};">
                    {escape(tier.label)}
                </span>
            </div>
            <div class="tf-mat-prov"><strong>Model Scope Notice:</strong> {escape(guide["disclaimer"])}</div>
        </div>
        """
    )

    k1, k2, k3, k4, k5 = st.columns(5, gap="small")
    k1.metric("Product Mass", f"{dossier['product_mass_kg']:,.2f} kg")
    k2.metric("Iron Content (Est.)", f"{dossier['fe_wt_pct']:.2f}%")
    k3.metric("Carbon (Est.)", f"{dossier['c_wt_pct']:.2f}%")
    k4.metric("Silicon (Est.)", f"{dossier['si_est_wt_pct']:.2f}%")
    k5.metric("Est. Slag Output", f"{slag['estimated_slag_mass_kg']:,.1f} kg")

    theme_mode = str(st.session_state.get("tf_theme_mode", "dark") or "dark")
    xrf_rows = dossier["xrf_simulated_profile"]
    phase_rows = guide["conceptual_phases"]

    col_xrf, col_phase = st.columns(2, gap="medium")
    with col_xrf:
        fig_xrf = go.Figure(
            go.Bar(
                x=[r["estimated_wt_pct"] for r in xrf_rows][::-1],
                y=[r["symbol"] for r in xrf_rows][::-1],
                orientation="h",
                text=[f"{r['estimated_wt_pct']:.2f}%" for r in xrf_rows][::-1],
                textposition="auto",
                marker_color=["#7c7770", "#8f7fb8", "#6e9aa8", "#b4835a"],
            )
        )
        apply_editorial_plotly_layout(
            fig_xrf,
            title="Simulated Elemental Profile (Model · Not Empirical XRF)",
            xaxis_title="Model-Estimated Weight Fraction (%)",
            yaxis_title=None,
            height=270,
            theme_mode=theme_mode,
        )
        st.plotly_chart(
            fig_xrf,
            width="stretch",
            theme=None,
            config={"displaylogo": False, "responsive": True, "displayModeBar": False},
            key="bf_lab_xrf_chart",
        )

    with col_phase:
        fig_phase = go.Figure(
            go.Bar(
                x=[p["indicative_share_pct"] for p in phase_rows][::-1],
                y=[p["phase"] for p in phase_rows][::-1],
                orientation="h",
                text=[f"~{p['indicative_share_pct']}%" for p in phase_rows][::-1],
                textposition="auto",
                marker_color=["#9c79c0", "#5d90c8", "#c99a70"],
            )
        )
        apply_editorial_plotly_layout(
            fig_phase,
            title="Conceptual Solidification Phases (Educational Guide Only)",
            xaxis_title="Conceptual Indicative Share (%)",
            yaxis_title=None,
            height=270,
            theme_mode=theme_mode,
        )
        st.plotly_chart(
            fig_phase,
            width="stretch",
            theme=None,
            config={"displaylogo": False, "responsive": True, "displayModeBar": False},
            key="bf_lab_phase_chart",
        )

    d1, d2 = st.columns(2, gap="medium")
    with d1:
        st.markdown('<div class="tf-section-bar">Chemical Composition &amp; Simulated XRF Channels</div>', unsafe_allow_html=True)
        xrf_df = pd.DataFrame(
            [
                {
                    "Element": r["element"],
                    "Ref (keV)": r["channel_kev"],
                    "Est. wt%": r["estimated_wt_pct"],
                    "Estimation Basis": r["basis"],
                }
                for r in xrf_rows
            ]
        )
        st.dataframe(xrf_df, width="stretch", hide_index=True)

        st.markdown('<div class="tf-section-bar">Slag Characteristics &amp; Operating Envelope</div>', unsafe_allow_html=True)
        st.markdown(f"- **Indicative Fluidity Regime:** {slag['indicative_fluidity_regime']}")
        st.markdown(f"- **Limestone Charged:** {slag['limestone_charged_kg']:,.1f} kg (`{slag['documented_cao_from_limestone_kg']:,.1f} kg CaO` via IUPAC CaCO3 stoichiometry)")
        st.markdown(f"- **Dolomite Assay Status:** {slag['dolomite_cao_mgo_status']}")
        st.markdown(f"- **Basicity (B2 = CaO/SiO2):** `{slag['basicity_b2_status']}`")

    with d2:
        st.markdown('<div class="tf-section-bar">Conceptual Microstructure &amp; Experimental Run Context</div>', unsafe_allow_html=True)
        st.markdown(f"**Primary Constituent (Educational Guide):** {guide['primary_constituent']}")
        st.write(guide["microstructure_summary"])
        st.markdown(
            f"**Operating Conditions:** Hot Blast `{float(proc.get('hot_blast_temperature_c', 1150.0)):.0f} °C` · "
            f"Blast Vol `{float(proc.get('blast_volume_nm3_per_thm', 1150.0)):,.0f} Nm3/tHM` · "
            f"O2 `{float(proc.get('oxygen_enrichment_pct', 23.0)):.1f}%` · "
            f"Pressure `{float(proc.get('furnace_pressure_bar', 2.5)):.1f} bar`"
        )
        st.caption(f"Calculation Path: {proc.get('calculation_mode', 'Deterministic Process Summary')}")
        if dossier["charge_feedstock"]:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "Charge Material": f["name"],
                            "Formula": f["formula"],
                            "Mass (kg)": f["mass_kg"],
                            "Fe Grade": f["iron_content_pct"],
                        }
                        for f in dossier["charge_feedstock"]
                    ]
                ),
                width="stretch",
                hide_index=True,
            )

    st.markdown('<div class="tf-section-bar">Researcher Laboratory Notebook</div>', unsafe_allow_html=True)
    note_key = f"bf_lab_notes_{selected_id}"
    if note_key not in st.session_state:
        st.session_state[note_key] = dossier["research_notes"]
    st.text_area(
        f"Observations & Metallurgical Hypothesis Notes ({selected_id})",
        key=note_key,
        max_chars=MAX_RESEARCH_NOTE_CHARS,
        height=120,
        placeholder="Document burden behavior, slag flux observations, thermal efficiency hypotheses, or comparison notes...",
    )
    st.button(
        "Save Laboratory Notes",
        key="bf_lab_save_notes_btn",
        type="primary",
        on_click=_cb_save_specimen_notes,
        args=(store, owner_email, selected_id),
    )


def _render_zone_05_historical_archive(
    experiments: list[dict[str, Any]],
    inventory_items: list[dict[str, Any]],
) -> None:
    """Render searchable Historical Experiment Archive, lineage explorer, and CSV/JSON exports."""
    st.markdown(
        '<div class="tf-section-bar">Zone 05 · Historical Experiments &amp; Research Campaign Archive</div>',
        unsafe_allow_html=True,
    )
    analytics = compute_archive_analytics(experiments, inventory_items)
    a1, a2, a3, a4 = st.columns(4, gap="small")
    a1.metric("Total Experiments", f"{analytics['total_experiments']}")
    a2.metric("Completed / Claimed", f"{analytics['completed_or_claimed']}")
    a3.metric("Materials Explored", f"{analytics['materials_explored_count']} / {analytics['total_catalog_materials']}")
    a4.metric("Annotated Specimens", f"{analytics['annotated_specimens_count']} / {analytics['specimens_claimed_count']}")

    if not experiments:
        st.info("No historical runs archived yet. Configure a batch in Zone 02 to begin your campaign log.")
        return

    af1, af2 = st.columns([1.0, 2.0], gap="medium")
    status_options = ["all", "configured", "running", "completed", "claimed"]
    with af1:
        status_filter = st.selectbox(
            "Filter Archive Status",
            options=status_options,
            format_func=lambda s: "All Statuses" if s == "all" else s.upper(),
            key="bf_arch_status_filter",
        )
    with af2:
        search_query = st.text_input(
            "Search Campaign Archive (Run ID, Material, Specimen ID, Notes)",
            key="bf_arch_search_query",
            placeholder="e.g. BF-2026, Hematite, Pig Iron, ITM-2026...",
        )

    archive_rows = build_historical_archive(
        experiments,
        inventory_items,
        status_filter=status_filter,
        query=search_query,
    )
    if not archive_rows:
        st.warning("No historical experiments match the current archive filters.")
        return

    df_archive = pd.DataFrame(
        [
            {
                "Experiment ID": r["experiment_id"],
                "Status": r["status"].upper(),
                "Input Charge": r["materials_summary"],
                "Total Mass (kg)": r["total_input_mass_kg"],
                "Blast (°C)": r["hot_blast_temperature_c"],
                "Specimen ID": r["item_id"] or "-",
                "Rarity": r["rarity"] or "-",
                "Est. Hot Metal (kg)": r["estimated_hot_metal_mass_kg"] if r["estimated_hot_metal_mass_kg"] is not None else "-",
                "Lab Notes": "Saved" if str(r["research_notes"]).strip() else "-",
            }
            for r in archive_rows
        ]
    )
    st.dataframe(df_archive, width="stretch", hide_index=True)

    run_ids = [r["experiment_id"] for r in archive_rows]
    run_lookup = {r["experiment_id"]: r for r in archive_rows}
    selected_run_id = st.selectbox(
        "Inspect Archived Experiment Lineage",
        options=run_ids,
        format_func=lambda eid: f"{eid} · {run_lookup[eid]['status'].upper()} ({run_lookup[eid]['item_id'] or 'Unclaimed'})",
        key="bf_arch_inspect_run",
    )
    rec = run_lookup[selected_run_id]
    with st.expander(f"Experiment Lineage · {selected_run_id}", expanded=False):
        l_col, r_col = st.columns(2, gap="medium")
        with l_col:
            st.markdown(f"**Created (UTC):** `{rec['created_at'] or '-'}`")
            st.markdown(f"**Started (UTC):** `{rec['started_at'] or '-'}`")
            st.markdown(f"**Completed (UTC):** `{rec['completed_at'] or '-'}`")
            st.markdown(f"**Claimed (UTC):** `{rec['claimed_at'] or '-'}`")
        with r_col:
            st.markdown(f"**Materials:** {rec['materials_summary']}")
            st.markdown(f"**Calculation Mode:** {rec['calculation_mode']}")
            st.markdown(f"**Linked Specimen:** `{rec['item_id'] or 'Not yet claimed'}` ({rec['rarity'] or '-'})")
            if str(rec["research_notes"]).strip():
                st.markdown(f"**Saved Lab Notes:** {rec['research_notes']}")

    ex1, ex2 = st.columns(2, gap="small")
    with ex1:
        st.download_button(
            "Download Research Archive (CSV)",
            data=export_archive_records_csv(archive_rows),
            file_name="thermoforge_research_archive.csv",
            mime="text/csv",
            key="bf_arch_dl_csv",
            width="stretch",
        )
    with ex2:
        st.download_button(
            "Download Research Archive (JSON)",
            data=export_archive_records_json(archive_rows),
            file_name="thermoforge_research_archive.json",
            mime="application/json",
            key="bf_arch_dl_json",
            width="stretch",
        )

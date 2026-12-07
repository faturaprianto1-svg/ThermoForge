"""Blast Furnace Studio page integrating 3D Studio, NIST-JANAF Workbench, Operating Scenario, and Audit."""

from __future__ import annotations

import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app.studios.sankey_builder import (
    build_creative_fun_sankey,
    build_flexible_sankey,
    build_professional_sankey,
)
from app.studios.solution_steps import frac, render_solution_steps, ufrac
from app.ui.theme import apply_editorial_plotly_layout
from app.visualizations.blast_furnace_studio import render_blast_furnace_studio
from thermoforge.equipment import BlastFurnace, EquipmentRegistry, EquipmentSpecification
from thermoforge.simulation import (
    EquipmentSimulationRegistry,
    SimulationExecutor,
    SimulationRegistry,
)
from thermoforge.simulation.models import BlastFurnaceReductionEquilibriumModel
from thermoforge.thermodynamics import (
    BlastFurnaceBalanceInput,
    BlastFurnaceOperatingScenario,
    FurnaceBalanceError,
    MissingThermodynamicDataError,
    REACTIONS,
    ThermodynamicRangeError,
    compute_blast_furnace_balance,
    evaluate_operating_scenario,
    evaluate_reaction,
    evaluate_reaction_curve,
    get_default_database,
    get_reaction_availability,
)


def _get_blast_furnace_executor() -> tuple[BlastFurnace, SimulationExecutor]:
    """Wire BlastFurnace equipment to BlastFurnaceReductionEquilibriumModel via SimulationExecutor."""
    specs = (
        EquipmentSpecification(
            key="tuyere_count",
            value=12,
            unit="count",
            description="Number of radial hot-blast tuyeres in the illustrative 3D studio geometry.",
        ),
        EquipmentSpecification(
            key="janaf_species_tables",
            value=16,
            unit="tables",
            description="Number of NIST-JANAF SRD 13 thermochemical species/phase tables loaded.",
        ),
    )
    furnace = BlastFurnace(specifications=specs)
    eq_reg = EquipmentRegistry()
    eq_reg.register(furnace)

    sim_reg = SimulationRegistry()
    sim_reg.register(BlastFurnaceReductionEquilibriumModel())

    mapping = EquipmentSimulationRegistry(eq_reg, sim_reg)
    mapping.assign("blast_furnace", "blast_furnace_reduction_equilibrium")
    return furnace, SimulationExecutor(mapping)


def render_blast_furnace_studio_page(page_header_fn, log_calc_fn, theme_mode: str = "dark") -> None:
    """Render the complete Blast Furnace Studio engineering workstation."""
    page_header_fn(
        "Module 05 · Integrated Metallurgical Workstation",
        "Blast Furnace Studio",
        "Interactive 3D process explorer paired with a traceable NIST-JANAF SRD 13 thermodynamic workbench.",
        badge="STUDIO + NIST-JANAF",
    )

    # Read or initialize persistent operating scenario parameters in session_state
    scenario_defaults = {
        "bfs_blast_temp_c": 1150.0,
        "bfs_top_pressure": 2.5,
        "bfs_o2_frac": 0.23,
        "bfs_coke_rate": 460.0,
        "bfs_blast_vol": 1150.0,
        "bfs_zone_temp_k": 1200.0,
        "bfs_co_frac": 0.72,
    }
    for k, v in scenario_defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    scenario = BlastFurnaceOperatingScenario(
        blast_temperature_c=float(st.session_state["bfs_blast_temp_c"]),
        top_pressure_bar_abs=float(st.session_state["bfs_top_pressure"]),
        blast_oxygen_fraction=float(st.session_state["bfs_o2_frac"]),
        coke_rate_kg_per_thm=float(st.session_state["bfs_coke_rate"]),
        hot_blast_volume_nm3_per_thm=float(st.session_state["bfs_blast_vol"]),
        zone_temperature_k=float(st.session_state["bfs_zone_temp_k"]),
        gas_co_fraction_of_co_co2=float(st.session_state["bfs_co_frac"]),
    )
    scenario_out = evaluate_operating_scenario(scenario)
    wustite_rxn = scenario_out["zone_reactions"]["wustite_nonstoich_to_iron"]

    tab_3d, tab_rxn, tab_balance, tab_ops, tab_audit = st.tabs(
        [
            "3D Studio & Explorer",
            "NIST-JANAF Reaction Workbench",
            "Mass & Heat Balance + Sankey",
            "Operating Scenario & Balances",
            "NIST-JANAF Provenance & Audit",
        ]
    )

    # ==========================================================
    # TAB 1: 3D STUDIO & COMPONENT EXPLORER
    # ==========================================================
    with tab_3d:
        st.caption(
            "Illustrative 3D geometry & flows (not CFD) · Bottom-left overlay reflects your NIST-JANAF Operating Scenario."
        )
        render_blast_furnace_studio(
            height=760,
            scenario_context={
                "blast_temperature_c": scenario.blast_temperature_c,
                "top_pressure_bar_abs": scenario.top_pressure_bar_abs,
                "zone_temperature_k": scenario.zone_temperature_k,
                "gas_co_fraction_of_co_co2": scenario.gas_co_fraction_of_co_co2,
                "wustite_dg": float(
                    wustite_rxn.delta_r_g_actual_kj_mol
                    if wustite_rxn.delta_r_g_actual_kj_mol is not None
                    else wustite_rxn.delta_r_g_std_kj_mol
                ),
            },
        )

    # ==========================================================
    # TAB 2: NIST-JANAF REACTION WORKBENCH
    # ==========================================================
    with tab_rxn:
        st.markdown(
            "Select a metallurgical reaction to inspect stoichiometric conservation, valid NIST-JANAF "
            "temperature intervals, ΔrH°(T), ΔrS°(T), ΔrG°(T), equilibrium constant K(T), and Fe–C–O equilibrium lines."
        )

        left_ctrl, right_viz = st.columns([1.05, 1.55], gap="large")

        with left_ctrl:
            rxn_ids = list(REACTIONS.keys())
            selected_rxn_id = st.selectbox(
                "Blast Furnace Reaction",
                rxn_ids,
                format_func=lambda rid: f"{REACTIONS[rid].name} ({REACTIONS[rid].furnace_zone})",
                key="bfs_rxn_id",
            )
            rxn_def = REACTIONS[selected_rxn_id]
            avail = get_reaction_availability(selected_rxn_id)

            st.markdown(f"**Equation:** `{rxn_def.equation_display}`")
            st.caption(
                f"Furnace Zone: {rxn_def.furnace_zone} · "
                f"{'Simplified representation' if rxn_def.is_simplified else 'Stoichiometric reaction'}"
            )
            st.write(rxn_def.description)

            if not avail["available"]:
                st.error(
                    f"**Calculation Blocked: Missing NIST-JANAF Data**\n\n{avail['reason']}\n\n"
                    f"Affected species: `{', '.join(avail['missing_species'])}`"
                )
            else:
                v_min = float(avail["valid_min_k"])
                v_max = float(avail["valid_max_k"])
                s_min = float(math.ceil(v_min * 100.0) / 100.0)
                s_max = float(math.floor(v_max * 100.0) / 100.0)
                if s_max <= s_min:
                    s_min, s_max = v_min, v_max
                rxn_temp_key = f"bfs_rxn_temp_{selected_rxn_id}"
                default_t = min(max(1200.0, s_min), s_max)
                if rxn_temp_key not in st.session_state:
                    st.session_state[rxn_temp_key] = float(round(default_t, 1))
                st.session_state[rxn_temp_key] = float(
                    min(max(float(st.session_state[rxn_temp_key]), s_min), s_max)
                )
                rxn_temp_k = st.slider(
                    "Reaction Temperature T (K)",
                    min_value=s_min,
                    max_value=s_max,
                    step=10.0,
                    key=rxn_temp_key,
                )
                st.caption(
                    f"Valid overlapping NIST-JANAF interval: **{v_min:.2f} K – {v_max:.1f} K** "
                    f"(strictly enforced; extrapolation disabled)."
                )

                use_nonstandard = st.checkbox(
                    "Compute non-standard ΔrG = ΔrG° + RT ln(Q) from gas partial pressures",
                    value=True,
                    key="bfs_use_q",
                )
                gas_pressures: dict[str, float] | None = None
                if use_nonstandard:
                    g1, g2, g3 = st.columns(3)
                    with g1:
                        p_co = st.number_input("p(CO) [bar]", min_value=0.001, max_value=10.0, value=0.35, step=0.05, key="bfs_q_co")
                    with g2:
                        p_co2 = st.number_input("p(CO₂) [bar]", min_value=0.001, max_value=10.0, value=0.15, step=0.05, key="bfs_q_co2")
                    with g3:
                        p_o2 = st.number_input("p(O₂) [bar]", min_value=1e-12, max_value=5.0, value=0.21, format="%.4g", key="bfs_q_o2")
                    gas_pressures = {"CO": p_co, "CO2": p_co2, "O2": p_o2}

                try:
                    res = evaluate_reaction(
                        selected_rxn_id,
                        rxn_temp_k,
                        gas_partial_pressures_bar=gas_pressures,
                    )

                    if st.button("Log Reaction Result to History", key="bfs_log_rxn"):
                        log_calc_fn(
                            "JANAF Reaction",
                            f"{rxn_def.equation_display} @ {rxn_temp_k:.0f} K: ΔrG°={res.delta_r_g_std_kj_mol:.2f} kJ/mol",
                        )
                        st.rerun()

                    m1, m2 = st.columns(2)
                    m1.metric("ΔrH° (kJ/mol)", f"{res.delta_r_h_kj_mol:.2f}")
                    m2.metric("ΔrS° (J·mol⁻¹·K⁻¹)", f"{res.delta_r_s_j_mol_k:.2f}")

                    m3, m4 = st.columns(2)
                    m3.metric("ΔrG° (kJ/mol)", f"{res.delta_r_g_std_kj_mol:.2f}")
                    m4.metric("log₁₀ K (dimensionless)", f"{res.log10_k:.3f}")

                    if res.delta_r_g_actual_kj_mol is not None:
                        st.metric(
                            "Non-standard ΔrG (kJ/mol)",
                            f"{res.delta_r_g_actual_kj_mol:.2f}",
                            delta=f"Q = {res.reaction_quotient_q:.4g} · {'Forward favorable' if res.delta_r_g_actual_kj_mol < 0 else 'Reverse favorable'}",
                        )

                    basis_tag = "Interpolated inside single-phase segment" if res.interpolated else "Exact NIST-JANAF grid point"
                    st.info(
                        f"**Data Source:** NIST-JANAF SRD 13 (4th Ed., 1998) · **Basis:** {basis_tag}\n\n"
                        f"**Equilibrium vs. Kinetics Notice:** Thermodynamic favorability (ΔrG < 0) does NOT measure reaction rate "
                        f"or guarantee equilibrium attainment in the blast furnace."
                    )

                    with st.expander("Species Data Provenance & Explicit Assumptions"):
                        st.dataframe(pd.DataFrame(res.species_sources), width="stretch", hide_index=True)
                        for a in res.assumptions:
                            st.markdown(f"- {a}")

                    rxn_steps = [
                        {
                            "step": "1",
                            "title": "Verify Valid Overlapping NIST-JANAF Interval",
                            "formula": f"{rxn_def.equation_display}   |   T = {rxn_temp_k:.1f} K ∈ [{v_min:.1f}, {v_max:.1f}] K",
                            "detail": f"Evaluating within the experimental NIST-JANAF SRD 13 table bounds ({basis_tag.lower()}) without ungrounded extrapolation.",
                        },
                        {
                            "step": "2",
                            "title": "Compute Standard Gibbs Free Energy & Equilibrium Constant",
                            "formula_html": (
                                f"ΔrG°(T) = ΔrH° - T · {frac('ΔrS°', '1000')} = "
                                f"({res.delta_r_h_kj_mol:.2f}) - ({rxn_temp_k:.1f})({frac(f'{res.delta_r_s_j_mol_k:.2f}', '1000')}) = "
                                f"{res.delta_r_g_std_kj_mol:.2f} {ufrac('kJ', 'mol')}"
                            ),
                            "detail_html": (
                                f"From ΔrG° = -R T ln(K), isolating ln(K) = {frac('-ΔrG° × 1000', 'R T', small=True)} gives log₁₀(K) = {res.log10_k:.3f}."
                            ),
                        },
                    ]
                    if res.delta_r_g_actual_kj_mol is not None:
                        rxn_steps.append(
                            {
                                "step": "3",
                                "title": "Apply Non-Standard Gas Partial Pressure Correction",
                                "formula_html": (
                                    f"ΔrG = ΔrG° + R T ln(Q) = ({res.delta_r_g_std_kj_mol:.2f}) + (8.31446e-3)({rxn_temp_k:.1f}) ln({res.reaction_quotient_q:.4g}) = "
                                    f"{res.delta_r_g_actual_kj_mol:.2f} {ufrac('kJ', 'mol')}"
                                ),
                                "detail": (
                                    "Negative ΔrG shows thermodynamic driving force toward products under the selected CO and CO₂ partial pressures; remember ΔrG indicates equilibrium direction rather than reaction rate."
                                ),
                            }
                        )
                    render_solution_steps(
                        f"How to Evaluate {rxn_def.name}",
                        rxn_steps,
                        takeaway_html=f"Thermochemical spontaneity depends on both temperature T and gas atmosphere quotient Q = {frac('Π p_products', 'Π p_reactants', small=True)}.",
                    )

                except (MissingThermodynamicDataError, ThermodynamicRangeError, ValueError) as exc:
                    st.error(str(exc))

        with right_viz:
            if avail["available"]:
                v_min = max(300.0, float(avail["valid_min_k"]))
                v_max = min(2200.0, float(avail["valid_max_k"]))
                curve = evaluate_reaction_curve(selected_rxn_id, v_min, v_max, n_points=45)
                temps_c = [pt.temperature_k for pt in curve]
                dgs = [pt.delta_r_g_std_kj_mol for pt in curve]
                dhs = [pt.delta_r_h_kj_mol for pt in curve]

                fig_dg = go.Figure()
                fig_dg.add_trace(go.Scatter(x=temps_c, y=dgs, name="ΔrG°(T) [kJ/mol]", line=dict(color="#B4835A", width=3)))
                fig_dg.add_trace(go.Scatter(x=temps_c, y=dhs, name="ΔrH°(T) [kJ/mol]", line=dict(color="#7D8B97", width=2.2, dash="dot")))
                fig_dg.add_hline(y=0.0, line_dash="dash", line_color="#6F8E72", annotation_text="ΔrG° = 0 (K = 1)")
                apply_editorial_plotly_layout(
                    fig_dg,
                    title=f"Reaction Thermodynamics: {rxn_def.name}",
                    xaxis_title="Temperature, T (K)",
                    yaxis_title="Molar Reaction Energy (kJ/mol)",
                    height=360,
                    margin=dict(l=16, r=16, t=54, b=84),
                    legend_bottom=True,
                    theme_mode=theme_mode,
                )
                fig_dg.update_layout(title_font_size=15.5)
                st.plotly_chart(
                    fig_dg,
                    width="stretch",
                    theme=None,
                    config={"displaylogo": False, "responsive": True},
                    key="bfs_rxn_dg_chart",
                )

            # Baur-Glaessner Fe-C-O Equilibrium Diagram via SimulationExecutor
            _, executor = _get_blast_furnace_executor()
            c_gas_sum = 0.42 * scenario.top_pressure_bar_abs
            sim_res = executor.execute(
                "blast_furnace",
                "blast_furnace_reduction_equilibrium",
                {
                    "t_min_k": 700.0,
                    "t_max_k": 1500.0,
                    "n_points": 41,
                    "total_c_gas_pressure_bar": c_gas_sum,
                },
            )
            t_grid = sim_res.outputs["temperature_k"]
            fig_bg = go.Figure()
            fig_bg.add_trace(go.Scatter(x=t_grid, y=sim_res.outputs["hematite_magnetite_co_pct"], name="3Fe₂O₃ ↔ 2Fe₃O₄", line=dict(color="#A85D4E", width=2)))
            fig_bg.add_trace(go.Scatter(x=t_grid, y=sim_res.outputs["magnetite_wustite_co_pct"], name="Fe₃O₄ ↔ 3FeO", line=dict(color="#B4835A", width=2.5)))
            fig_bg.add_trace(go.Scatter(x=t_grid, y=sim_res.outputs["wustite_iron_co_pct"], name="Fe₀.₉₄₇O ↔ Fe", line=dict(color="#6F8E72", width=3)))
            fig_bg.add_trace(go.Scatter(x=t_grid, y=sim_res.outputs["boudouard_co_pct"], name=f"Boudouard (P_c={c_gas_sum:.2f} bar)", line=dict(color="#7D8B97", width=2.5, dash="dash")))
            fig_bg.add_trace(
                go.Scatter(
                    x=[scenario.zone_temperature_k],
                    y=[scenario.gas_co_fraction_of_co_co2 * 100.0],
                    mode="markers+text",
                    text=["Scenario Point"],
                    textposition="top center",
                    name="Active Operating Scenario",
                    marker=dict(color="#AA8154", size=11, symbol="diamond"),
                )
            )
            apply_editorial_plotly_layout(
                fig_bg,
                title="Fe-C-O Baur-Glässner Equilibrium Curves (NIST-JANAF)",
                xaxis_title="Temperature, T (K)",
                yaxis_title="Equilibrium CO Share (%)",
                height=375,
                margin=dict(l=16, r=16, t=54, b=92),
                legend_bottom=True,
                theme_mode=theme_mode,
            )
            fig_bg.update_yaxes(range=[0, 102])
            st.plotly_chart(
                fig_bg,
                width="stretch",
                theme=None,
                config={"displaylogo": False, "responsive": True},
                key="bfs_baur_glassner_chart",
            )

    # ==========================================================
    # TAB 3: MASS BALANCE, HEAT BALANCE & 3-TYPE SANKEY DIAGRAMS
    # ==========================================================
    with tab_balance:
        st.markdown(
            "Configure burden grades, coke + PCI rates, target slag basicity "
            r"($B_2 = \frac{\mathrm{CaO}}{\mathrm{SiO}_2}$), "
            "and hot-blast conditions to close an exact **1,000 kg (1 tHM)** elemental mass balance and "
            "**298.15 K First-Law Heat Input & Heat Output** ledger."
        )

        bal_defaults = {
            "bal_hm_c": 4.3,
            "bal_hm_si": 0.7,
            "bal_ore_fe2o3": 86.0,
            "bal_coke_rate": 440.0,
            "bal_pci_rate": 120.0,
            "bal_b2": 1.15,
            "bal_eta_co": 48.0,
            "bal_blast_t": 1150.0,
            "bal_blast_o2": 23.0,
            "bal_hm_t": 1480.0,
            "bal_slag_t": 1520.0,
            "bal_top_t": 180.0,
        }
        for k, v in bal_defaults.items():
            st.session_state.setdefault(k, v)

        # Quick metallurgical operating presets
        def _apply_bal_preset(preset_name: str) -> None:
            if preset_name == "std":
                vals = dict(hm_c=4.3, hm_si=0.7, ore_fe2o3=86.0, coke=440.0, pci=120.0, b2=1.15, eta=48.0, blast_t=1150.0, blast_o2=23.0, hm_t=1480.0, slag_t=1520.0, top_t=180.0)
            elif preset_name == "high_pci":
                vals = dict(hm_c=4.4, hm_si=0.55, ore_fe2o3=89.0, coke=340.0, pci=200.0, b2=1.20, eta=50.0, blast_t=1240.0, blast_o2=26.5, hm_t=1490.0, slag_t=1530.0, top_t=165.0)
            else:
                vals = dict(hm_c=4.2, hm_si=0.90, ore_fe2o3=82.0, coke=540.0, pci=20.0, b2=1.10, eta=45.0, blast_t=1020.0, blast_o2=21.0, hm_t=1460.0, slag_t=1500.0, top_t=205.0)
            st.session_state["bal_hm_c"] = vals["hm_c"]
            st.session_state["bal_hm_si"] = vals["hm_si"]
            st.session_state["bal_ore_fe2o3"] = vals["ore_fe2o3"]
            st.session_state["bal_coke_rate"] = vals["coke"]
            st.session_state["bal_pci_rate"] = vals["pci"]
            st.session_state["bal_b2"] = vals["b2"]
            st.session_state["bal_eta_co"] = vals["eta"]
            st.session_state["bal_blast_t"] = vals["blast_t"]
            st.session_state["bal_blast_o2"] = vals["blast_o2"]
            st.session_state["bal_hm_t"] = vals["hm_t"]
            st.session_state["bal_slag_t"] = vals["slag_t"]
            st.session_state["bal_top_t"] = vals["top_t"]

        with st.container(key="bal_presets"):
            bp1, bp2, bp3 = st.columns(3, gap="small")
            bp1.button("Standard Industrial BF", key="bal_pre_std", width="stretch", on_click=_apply_bal_preset, args=("std",))
            bp2.button("High-PCI + O2 Enriched", key="bal_pre_pci", width="stretch", on_click=_apply_bal_preset, args=("high_pci",))
            bp3.button("Classical All-Coke Run", key="bal_pre_coke", width="stretch", on_click=_apply_bal_preset, args=("all_coke",))

        bal_res = None
        bal_ctrl, bal_out = st.columns([1.0, 1.58], gap="large")
        with bal_ctrl:
            st.markdown('<div class="tf-section-bar"><span>Burden &amp; Operating Inputs</span><span class="sub">Basis: 1 tHM</span></div>', unsafe_allow_html=True)
            hm_c_pct = st.number_input("Hot Metal Carbon, %C", 2.5, 5.5, step=0.1, key="bal_hm_c")
            hm_si_pct = st.number_input("Hot Metal Silicon, %Si", 0.1, 2.5, step=0.05, key="bal_hm_si")
            ore_grade = st.slider("Iron Ore Fe₂O₃ Grade (%)", 70.0, 98.0, step=0.5, key="bal_ore_fe2o3")
            coke_rate = st.slider("Metallurgical Coke Rate (kg per tHM)", 220.0, 750.0, step=10.0, key="bal_coke_rate")
            pci_rate = st.slider("PCI Coal Injection (kg per tHM)", 0.0, 260.0, step=10.0, key="bal_pci_rate")
            target_b2 = st.slider("Target Slag Basicity (B₂)", 0.70, 1.60, step=0.05, key="bal_b2")
            eta_co = st.slider("Top-Gas CO Utilization, η_CO (%)", 25.0, 65.0, step=1.0, key="bal_eta_co")
            b_temp_c = st.slider("Hot Blast Temperature (°C)", 600.0, 1400.0, step=25.0, key="bal_blast_t")
            b_o2_pct = st.slider("Blast O₂ Enrichment (%)", 20.5, 36.0, step=0.5, key="bal_blast_o2")
            hm_t_c = st.number_input("Hot Metal Tapping Temp (°C)", 1300.0, 1650.0, step=10.0, key="bal_hm_t")
            slag_t_c = st.number_input("Molten Slag Temp (°C)", 1350.0, 1700.0, step=10.0, key="bal_slag_t")
            top_t_c = st.number_input("Top Gas Off-Take Temp (°C)", 80.0, 400.0, step=10.0, key="bal_top_t")
            log_bal_btn = st.button("Log Mass & Heat Balance", key="bal_log_btn", width="stretch")

        with bal_out:
            try:
                bal_in = BlastFurnaceBalanceInput(
                    hot_metal_carbon_pct=float(hm_c_pct),
                    hot_metal_silicon_pct=float(hm_si_pct),
                    ore_fe2o3_pct=float(ore_grade),
                    coke_rate_kg_thm=float(coke_rate),
                    pci_rate_kg_thm=float(pci_rate),
                    target_slag_basicity_b2=float(target_b2),
                    top_gas_co_utilization_pct=float(eta_co),
                    blast_temperature_c=float(b_temp_c),
                    blast_oxygen_pct=float(b_o2_pct),
                    hot_metal_temp_c=float(hm_t_c),
                    slag_temp_c=float(slag_t_c),
                    top_gas_temp_c=float(top_t_c),
                )
                bal_res = compute_blast_furnace_balance(bal_in)

                if log_bal_btn:
                    log_calc_fn(
                        "BF Mass & Heat Balance",
                        f"Q_in={bal_res.total_heat_input_mj:,.0f} MJ/tHM, Ore={bal_res.iron_ore_rate_kg_thm:.0f} kg",
                    )
                    st.rerun()

                bm1, bm2, bm3, bm4 = st.columns(4)
                bm1.metric("Iron Ore (kg per tHM)", f"{bal_res.iron_ore_rate_kg_thm:,.1f}")
                bm2.metric("Slag & Flux (kg per tHM)", f"{bal_res.slag_rate_kg_thm:.0f} & {bal_res.limestone_rate_kg_thm:.0f}")
                bm3.metric("Hot Blast (Nm³ per tHM)", f"{bal_res.blast_volume_nm3_thm:,.0f}")
                bm4.metric("Total Heat Turnover", f"{bal_res.total_heat_input_mj:,.0f} MJ")

                st.caption(
                    f"Exact Elemental Mass Closure: **IN = {bal_res.total_mass_in_kg:,.2f} kg**, "
                    f"**OUT = {bal_res.total_mass_out_kg:,.2f} kg** per tHM (Δm = {bal_res.mass_closure_diff_kg:.2e} kg) · "
                    f"Dry Top Gas: **CO {bal_res.top_gas_co_vol_pct:.1f}%**, **CO₂ {bal_res.top_gas_co2_vol_pct:.1f}%**, **N₂ {bal_res.top_gas_n2_vol_pct:.1f}%**"
                )

                tbl_m1, tbl_m2 = st.columns(2, gap="medium")
                with tbl_m1:
                    st.markdown("**Mass Balance Ledger (kg per tHM)**")
                    m_rows = [
                        {"Side": "INPUT", "Stream": k, "Mass (kg per tHM)": round(v, 2)}
                        for k, v in bal_res.mass_in_kg.items()
                    ] + [
                        {"Side": "OUTPUT", "Stream": k, "Mass (kg per tHM)": round(v, 2)}
                        for k, v in bal_res.mass_out_kg.items()
                    ]
                    st.dataframe(pd.DataFrame(m_rows), width="stretch", hide_index=True)

                with tbl_m2:
                    st.markdown("**First-Law Heat Input & Heat Output (MJ per tHM)**")
                    h_rows = [
                        {
                            "Ledger": "HEAT INPUT",
                            "Stream": k,
                            "Energy (MJ per tHM)": round(v, 1),
                            "Share (%)": round((v / bal_res.total_heat_input_mj) * 100.0, 1),
                        }
                        for k, v in bal_res.heat_input_mj.items()
                    ] + [
                        {
                            "Ledger": "HEAT OUTPUT",
                            "Stream": k,
                            "Energy (MJ per tHM)": round(v, 1),
                            "Share (%)": round((v / bal_res.total_heat_output_mj) * 100.0, 1),
                        }
                        for k, v in bal_res.heat_output_mj.items()
                    ]
                    st.dataframe(pd.DataFrame(h_rows), width="stretch", hide_index=True)

            except (FurnaceBalanceError, ValueError) as exc:
                st.error(f"Mass & Heat Balance Parameter Error: {exc}")

        if bal_res is not None:
            bf_steps = [
                {
                    "step": "1",
                    "title": bal_res.worked_steps[0]["title"],
                    "formula_html": (
                        f'<span class="tf-eq-grp">m_Fe = 1000 × (1 - {frac("%C + %Si", "100")})</span>'
                        f'<span class="tf-eq-grp">&nbsp;|&nbsp; m_ore = {frac("m_Fe × M(Fe₂O₃)", "2 · M(Fe)")} × {frac("100", "%Fe₂O₃")}</span>'
                    ),
                    "detail": bal_res.worked_steps[0]["detail"],
                },
                {
                    "step": "2",
                    "title": bal_res.worked_steps[1]["title"],
                    "formula_html": (
                        f'<span class="tf-eq-grp">B₂ = {frac("CaO", "SiO₂")}</span>'
                        f'<span class="tf-eq-grp">&nbsp;|&nbsp; m_CaO = B₂ × (m_SiO₂,in - m_SiO₂,red)</span>'
                        f'<span class="tf-eq-grp">&nbsp;|&nbsp; m_CaCO₃ = m_CaO × {frac("M(CaCO₃)", "M(CaO)")}</span>'
                    ),
                    "detail": bal_res.worked_steps[1]["detail"],
                },
                {
                    "step": "3",
                    "title": bal_res.worked_steps[2]["title"],
                    "formula_html": (
                        f'<span class="tf-eq-grp">n_O,blast = (n_CO + 2 n_CO₂,fuel) - (n_O,ore + n_O,SiO₂ + n_O,PCI)</span>'
                        f'<span class="tf-eq-grp">&nbsp;|&nbsp; η_CO = {frac("n_CO₂,fuel", "n_C,fuel")} × 100%</span>'
                        f'<span class="tf-eq-grp">&nbsp;|&nbsp; V_blast = n_blast × 0.022414 {ufrac("Nm³", "mol")}</span>'
                    ),
                    "detail": bal_res.worked_steps[2]["detail"],
                },
                {
                    "step": "4",
                    "title": bal_res.worked_steps[3]["title"],
                    "formula_html": (
                        f'<span class="tf-eq-grp">Σ Q_in = Q(C→CO) + Q(CO→CO₂) + Q_blast + Q_slag,form</span>'
                        f'<span class="tf-eq-grp">= Σ Q_process + Q_wall_loss</span>'
                        f'<span class="tf-eq-grp">&nbsp;|&nbsp; η_th = {frac("Q_red + Q_HM + Q_slag", "Σ Q_in")} × 100%</span>'
                    ),
                    "detail": bal_res.worked_steps[3]["detail"],
                },
            ]
            render_solution_steps(
                "How to Solve Blast Furnace Mass Balance & First-Law Heat Balance",
                bf_steps,
                takeaway_html=(
                    f"Apparent Process Thermal Utilization = {bal_res.thermal_efficiency_pct:.1f}% "
                    f"(Wall &amp; Cooling Losses = {bal_res.wall_and_cooling_loss_mj:,.1f} {ufrac('MJ', 'tHM')}, closing Q_in = Q_out exact)."
                ),
            )

            # ==========================================================
            # 3-TYPE INTERACTIVE SANKEY DIAGRAM SUITE (FULL-WIDTH STUDIO)
            # ==========================================================
            st.markdown(
                '<div class="tf-section-bar" style="margin-top:1.05rem;"><span>Thermal Flow Sankey Diagrams (3 Styles)</span><span class="sub">Live Coupling to Solved Heat Input &amp; Heat Output</span></div>',
                unsafe_allow_html=True,
            )
            sankey_mode = st.radio(
                "Select Sankey Visualization Mode",
                [
                    "Type 1 · Creative & Fun (Dapur Krusibel)",
                    "Type 2 · Professional Engineering Ledger",
                    "Type 3 · Flexible Interactive Builder",
                ],
                horizontal=True,
                key="bfs_sankey_mode",
            )

            if sankey_mode.startswith("Type 1"):
                fig_sk1 = build_creative_fun_sankey(bal_res, theme_mode=theme_mode)
                st.markdown(
                    '<div class="tf-mobile-swipe-hint">Swipe horizontally to inspect the full energy flow diagram.</div>',
                    unsafe_allow_html=True,
                )
                with st.container(key="bfs_sankey_wrap"):
                    st.plotly_chart(
                        fig_sk1,
                        width="stretch",
                        theme=None,
                        config={"displaylogo": False, "responsive": True},
                        key="bfs_sankey_creative",
                    )
                st.caption("Hover di setiap pita aliran untuk membaca cerita lucu di balik angka termodinamika real-time Anda!")
            elif sankey_mode.startswith("Type 2"):
                fig_sk2 = build_professional_sankey(bal_res, theme_mode=theme_mode)
                st.markdown(
                    '<div class="tf-mobile-swipe-hint">Swipe horizontally to inspect the full energy flow diagram.</div>',
                    unsafe_allow_html=True,
                )
                with st.container(key="bfs_sankey_wrap"):
                    st.plotly_chart(
                        fig_sk2,
                        width="stretch",
                        theme=None,
                        config={"displaylogo": False, "responsive": True},
                        key="bfs_sankey_pro",
                    )
                st.caption("Publication-grade First-Law energy diagram referenced to 298.15 K and 1,000 kg hot metal.")
            else:
                fx1, fx2, fx3, fx4 = st.columns(4, gap="small")
                with fx1:
                    sk_unit = st.selectbox("Display Unit", ["MJ/tHM", "GJ/tHM", "% Total Input"], key="sk_unit")
                with fx2:
                    sk_orient = st.selectbox("Orientation", [("Horizontal (L→R)", "h"), ("Vertical (Top→Down)", "v")], format_func=lambda x: x[0], key="sk_orient")[1]
                with fx3:
                    sk_pal = st.selectbox("Color Palette", ["Bronze & Charcoal", "Mineral Slate Blueprint", "Warm Thermal Ramp"], key="sk_pal")
                with fx4:
                    sk_group = st.slider("Group Minor Sinks < (%)", 0.0, 12.0, 2.5, step=0.5, key="sk_group")

                fx5, fx6, fx7 = st.columns([1.3, 1.0, 1.0], gap="small")
                with fx5:
                    sk_excl = st.multiselect("Exclude Specific Sink Streams", list(bal_res.heat_output_mj.keys()), default=[], key="sk_excl")
                with fx6:
                    sk_opacity = st.slider("Ribbon Opacity", 0.18, 0.85, 0.38, step=0.05, key="sk_opac")
                with fx7:
                    sk_title = st.text_input("Custom Diagram Title", value="Blast Furnace Custom Energy Flow", key="sk_title")

                fig_sk3, sk_rows = build_flexible_sankey(
                    bal_res,
                    unit_mode=sk_unit,
                    orientation=sk_orient,
                    palette_name=sk_pal,
                    min_share_pct=float(sk_group),
                    link_opacity=float(sk_opacity),
                    excluded_outputs=sk_excl,
                    custom_title=sk_title,
                    theme_mode=theme_mode,
                )
                if not any(r["Direction"] == "Heat Output" for r in sk_rows):
                    st.warning("All output sinks are currently excluded. Deselect at least one sink stream to show outgoing destination flows.")
                st.markdown(
                    '<div class="tf-mobile-swipe-hint">Swipe horizontally or switch Orientation to Vertical (Top->Down) for compact mobile viewing.</div>',
                    unsafe_allow_html=True,
                )
                with st.container(key="bfs_sankey_wrap"):
                    st.plotly_chart(
                        fig_sk3,
                        width="stretch",
                        theme=None,
                        config={"displaylogo": False, "responsive": True},
                        key="bfs_sankey_flex",
                    )

                sk_df = pd.DataFrame(sk_rows)
                d_left, d_right = st.columns([2.5, 1.0])
                with d_left:
                    with st.expander("Inspect Custom Sankey Edge Table"):
                        st.dataframe(sk_df, width="stretch", hide_index=True)
                with d_right:
                    st.download_button(
                        "Download Sankey CSV",
                        data=sk_df.to_csv(index=False),
                        file_name="thermoforge_bf_sankey_flows.csv",
                        mime="text/csv",
                        key="bfs_sankey_csv",
                        width="stretch",
                    )

    # ==========================================================
    # TAB 4: OPERATING SCENARIO & BALANCES
    # ==========================================================
    with tab_ops:
        st.markdown(
            "Adjust operating parameters to explore how blast conditions and gas composition affect "
            "ideal-gas molar flow, sensible blast preheat, stoichiometric carbon references, and NIST-JANAF zone driving forces."
        )

        col_in, col_out = st.columns([1, 1.45], gap="large")
        with col_in:
            st.subheader("Scenario Inputs (USER INPUT)")
            st.slider("Hot Blast Temperature (°C)", 600.0, 1400.0, step=25.0, key="bfs_blast_temp_c")
            st.slider("Top Pressure (bar abs)", 1.0, 5.0, step=0.1, key="bfs_top_pressure")
            st.slider("Blast O₂ Mole Fraction", 0.21, 0.35, step=0.01, key="bfs_o2_frac")
            st.slider("Hot Blast Flow (Nm³/tHM)", 800.0, 1600.0, step=25.0, key="bfs_blast_vol")
            st.slider("Coke Rate (kg/tHM)", 280.0, 700.0, step=10.0, key="bfs_coke_rate")
            st.slider("Selected Zone Temperature (K)", 600.0, 1650.0, step=25.0, key="bfs_zone_temp_k")
            st.slider("Assumed Gas CO/(CO+CO₂)", 0.05, 0.98, step=0.02, key="bfs_co_frac")

        with col_out:
            st.subheader("Calculated Metrics & Explicit Provenance")
            calc = scenario_out["calculated"]
            tags = scenario_out["provenance_tags"]

            c1, c2 = st.columns(2)
            c1.metric("Hot Blast Molar Input (mol/tHM)", f"{calc['blast_moles_per_thm']:,.0f}")
            c1.caption(tags["blast_moles_per_thm"])
            c2.metric("Blast Preheat Enthalpy (MJ/tHM)", f"{calc['blast_preheat_mj_per_thm']:,.1f}")
            c2.caption(tags["blast_preheat_mj_per_thm"])

            c3, c4 = st.columns(2)
            c3.metric("Stoich. Pure Fe₂O₃ Basis (kg/t Fe)", f"{calc['theoretical_pure_fe2o3_kg_per_t_fe']:,.1f}")
            c3.caption(tags["theoretical_pure_fe2o3_kg_per_t_fe"])
            c4.metric("Input Fixed Carbon (kg/tHM)", f"{calc['input_fixed_carbon_kg_per_thm']:,.1f}")
            c4.caption(f"{tags['input_fixed_carbon_kg_per_thm']} · Stoich min C→CO: {calc['stoich_carbon_direct_co_kg_per_t_fe']:.1f} kg/t Fe")

            st.markdown("#### Zone Reaction Driving Forces at Selected Scenario")
            st.caption(
                f"Evaluated at T = {scenario.zone_temperature_k:.0f} K, "
                f"assumed p(CO) = {calc['assumed_p_co_bar']:.3f} bar, "
                f"p(CO₂) = {calc['assumed_p_co2_bar']:.3f} bar."
            )
            rxn_rows = []
            for r_id, r_res in scenario_out["zone_reactions"].items():
                dg_act = r_res.delta_r_g_actual_kj_mol
                dg_effective = dg_act if dg_act is not None else r_res.delta_r_g_std_kj_mol
                direction_label = (
                    "Forward (ΔrG < 0)"
                    if dg_effective < -1e-6
                    else "Reverse (ΔrG > 0)"
                    if dg_effective > 1e-6
                    else "Equilibrium (ΔrG ≈ 0)"
                )
                rxn_rows.append(
                    {
                        "Reaction": r_res.equation_display,
                        "ΔrH° (kJ per mol)": round(r_res.delta_r_h_kj_mol, 2),
                        "ΔrG° (kJ per mol)": round(r_res.delta_r_g_std_kj_mol, 2),
                        "ΔrG(T,Q) (kJ per mol)": round(dg_act, 2) if dg_act is not None else None,
                        "Direction": direction_label,
                    }
                )
            st.dataframe(pd.DataFrame(rxn_rows), width="stretch", hide_index=True)

    # ==========================================================
    # TAB 5: PROVENANCE, SIDE-BY-SIDE COMPARISON & AUDIT
    # ==========================================================
    with tab_audit:
        db = get_default_database()
        prov = db.dataset_provenance()
        furnace, _ = _get_blast_furnace_executor()

        st.markdown("### NIST-JANAF SRD 13 Dataset Provenance")
        st.caption(
            f"Dataset: `{prov['dataset_id']}` · Source: {prov['source']} · DOI: `{prov['doi']}` · Accessed: `{prov['accessed_utc']}`"
        )

        tbl_rows = [
            {
                "Species Key": t.species_key,
                "JANAF ID": t.table_id,
                "Name": t.name,
                "CAS": t.cas,
                "Valid Range (K)": f"{t.valid_min_k:.2f} – {t.valid_max_k:.1f}",
                "ΔfH°(298.15 K) [kJ per mol]": t.delta_f_h_298_kj_mol,
                "Segments": len(t.segments),
                "SHA-256 (prefix)": t.sha256[:12],
                "Notes": t.notes,
            }
            for t in db.list_tables()
        ]
        st.dataframe(pd.DataFrame(tbl_rows), width="stretch", hide_index=True)

        st.markdown("### Missing Data & Strict Non-Fabrication Policy")
        for missing in db.missing_species_notes():
            st.warning(
                f"**{missing['formula']} ({missing['name']})**: {missing['reason']} "
                f"Policy: {missing['policy']}"
            )

        st.markdown("### Equipment Platform Integration & Comparison")
        st.write(
            f"Wired Equipment Entity: **{furnace.metadata.name}** (`{furnace.metadata.id}`, {furnace.metadata.category}). "
            "Use the module selector above to switch directly between **Blast Furnace Studio** (thermo-equilibrium workstation) "
            "and **Blast Furnace 3D** (3rd-person research simulator and 8-stage anatomy viewer)."
        )

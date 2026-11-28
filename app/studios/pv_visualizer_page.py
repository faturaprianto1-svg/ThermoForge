"""Interactive P-V Process & Real-Gas Visualizer (boundary work, cycles, and van der Waals EOS)."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app.studios.solution_steps import frac, render_solution_steps, ufrac
from app.ui.theme import apply_editorial_plotly_layout
from thermoforge.calculators.ideal_gas import GAS_CONSTANT
from thermoforge.calculators.pv_processes import (
    PVProcessError,
    REAL_GASES,
    simulate_carnot_cycle,
    simulate_otto_cycle,
    simulate_pv_process,
)


def _apply_pv_preset(preset_key: str) -> None:
    if preset_key == "co2_critical":
        st.session_state["pv_mode"] = "Process Trajectory + Real-Gas EOS"
        st.session_state["pv_proc_type"] = "isothermal"
        st.session_state["pv_gas"] = "CO2"
        st.session_state["pv_n"] = 1.0
        st.session_state["pv_t1"] = 310.0
        st.session_state["pv_v1"] = 0.00025
        st.session_state["pv_v2"] = 0.0012
        st.session_state["pv_show_vdw"] = True
    elif preset_key == "trt_expansion":
        st.session_state["pv_mode"] = "Process Trajectory + Real-Gas EOS"
        st.session_state["pv_proc_type"] = "polytropic"
        st.session_state["pv_gas"] = "N2"
        st.session_state["pv_n"] = 1.0
        st.session_state["pv_t1"] = 410.0
        st.session_state["pv_v1"] = 0.012
        st.session_state["pv_v2"] = 0.028
        st.session_state["pv_k"] = 1.36
        st.session_state["pv_show_vdw"] = True
    elif preset_key == "blast_compress":
        st.session_state["pv_mode"] = "Process Trajectory + Real-Gas EOS"
        st.session_state["pv_proc_type"] = "polytropic"
        st.session_state["pv_gas"] = "N2"
        st.session_state["pv_n"] = 1.0
        st.session_state["pv_t1"] = 300.0
        st.session_state["pv_v1"] = 0.025
        st.session_state["pv_v2"] = 0.007
        st.session_state["pv_k"] = 1.40
        st.session_state["pv_show_vdw"] = True
    elif preset_key == "carnot":
        st.session_state["pv_mode"] = "Closed Thermodynamic Cycle"
        st.session_state["pv_cycle_type"] = "Carnot Cycle"
        st.session_state["pv_cyc_n"] = 1.0
        st.session_state["pv_carnot_th"] = 1200.0
        st.session_state["pv_carnot_tc"] = 300.0
        st.session_state["pv_carnot_v1"] = 0.010
        st.session_state["pv_carnot_v2"] = 0.030
        st.session_state["pv_cyc_gamma"] = 1.40
    elif preset_key == "otto":
        st.session_state["pv_mode"] = "Closed Thermodynamic Cycle"
        st.session_state["pv_cycle_type"] = "Ideal Otto Cycle"
        st.session_state["pv_cyc_n"] = 1.0
        st.session_state["pv_otto_t1"] = 300.0
        st.session_state["pv_otto_v1"] = 0.024
        st.session_state["pv_otto_r"] = 8.5
        st.session_state["pv_otto_t3"] = 1900.0
        st.session_state["pv_cyc_gamma"] = 1.40


def render_pv_visualizer_page(page_header_fn, log_calc_fn, theme_mode: str = "dark") -> None:
    """Render the upgraded P-V Process, Work Integral & Real-Gas EOS Lab."""
    page_header_fn(
        "Module 05 · Equation of State & Work Lab",
        "P-V Process & Real-Gas Lab",
        "Explore isothermal, isobaric, isochoric, polytropic pathways, boundary work ∫PdV, closed cycles, and van der Waals real-gas deviation.",
        badge="∫ P dV + vdW EOS",
    )

    defaults = {
        "pv_mode": "Process Trajectory + Real-Gas EOS",
        "pv_proc_type": "polytropic",
        "pv_gas": "CO2",
        "pv_n": 1.0,
        "pv_t1": 310.0,
        "pv_v1": 0.00025,
        "pv_v2": 0.00120,
        "pv_t2_iso": 520.0,
        "pv_k": 1.29,
        "pv_show_vdw": True,
        "pv_show_isotherms": True,
        "pv_cycle_type": "Carnot Cycle",
        "pv_cyc_n": 1.0,
        "pv_cyc_gamma": 1.40,
        "pv_carnot_th": 1200.0,
        "pv_carnot_tc": 300.0,
        "pv_carnot_v1": 0.010,
        "pv_carnot_v2": 0.030,
        "pv_otto_t1": 300.0,
        "pv_otto_v1": 0.024,
        "pv_otto_r": 8.5,
        "pv_otto_t3": 1900.0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    st.caption("REAL-WORLD ENGINEERING CASE PRESETS")
    with st.container(key="pv_presets"):
        pc1, pc2, pc3, pc4, pc5 = st.columns(5, gap="small")
        pc1.button("High-P CO₂", width="stretch", on_click=_apply_pv_preset, args=("co2_critical",))
        pc2.button("BF Top-Gas", width="stretch", on_click=_apply_pv_preset, args=("trt_expansion",))
        pc3.button("Hot Blast", width="stretch", on_click=_apply_pv_preset, args=("blast_compress",))
        pc4.button("Carnot 1200K", width="stretch", on_click=_apply_pv_preset, args=("carnot",))
        pc5.button("Otto r=8.5", width="stretch", on_click=_apply_pv_preset, args=("otto",))

    mode = st.radio(
        "Analysis Mode",
        ["Process Trajectory + Real-Gas EOS", "Closed Thermodynamic Cycle"],
        horizontal=True,
        key="pv_mode",
    )

    left_col, right_col = st.columns([1.0, 2.0], gap="large")

    # ==============================================================
    # MODE 1: PROCESS TRAJECTORY + VAN DER WAALS REAL-GAS COMPARISON
    # ==============================================================
    if mode == "Process Trajectory + Real-Gas EOS":
        with left_col:
            st.markdown('<div class="tf-section-bar"><span>Process Controls</span><span class="sub">Quasi-Static</span></div>', unsafe_allow_html=True)
            proc_type = st.selectbox(
                "Thermodynamic Process",
                ["isothermal", "polytropic", "isobaric", "isochoric"],
                format_func=lambda p: {
                    "isothermal": "Isothermal (T = const, PV = const)",
                    "polytropic": "Polytropic / Adiabatic (PVᵏ = const)",
                    "isobaric": "Isobaric (P = const)",
                    "isochoric": "Isochoric (V = const, W = 0)",
                }[p],
                key="pv_proc_type",
            )
            gas_key = st.selectbox(
                "Reference Real Gas (NIST SRD 69)",
                list(REAL_GASES.keys()),
                format_func=lambda g: f"{g} · {REAL_GASES[g].name}",
                key="pv_gas",
            )
            n_mol = st.number_input("Molar Amount, n (mol)", min_value=0.05, max_value=100.0, step=0.25, key="pv_n")
            t1_k = st.slider("Initial Temperature, T₁ (K)", 120.0, 1800.0, step=10.0, key="pv_t1")
            v1_m3 = st.number_input("Initial Volume, V₁ (m³)", min_value=0.00005, max_value=1.0, format="%.5f", step=0.0005, key="pv_v1")

            t2_iso_k = None
            poly_k = float(st.session_state["pv_k"])
            if proc_type == "isochoric":
                v2_m3 = v1_m3
                t2_iso_k = st.slider("Final Temperature, T₂ (K)", 120.0, 2000.0, step=15.0, key="pv_t2_iso")
            else:
                v2_m3 = st.number_input("Final Volume, V₂ (m³)", min_value=0.00005, max_value=1.0, format="%.5f", step=0.0005, key="pv_v2")
                if proc_type == "polytropic":
                    poly_k = st.slider(
                        f"Polytropic / Adiabatic Exponent k (γ₀={REAL_GASES[gas_key].gamma_300k})",
                        0.0,
                        2.0,
                        step=0.02,
                        key="pv_k",
                    )

            show_vdw = st.checkbox("Overlay van der Waals Real-Gas EOS", key="pv_show_vdw")
            show_isotherms = st.checkbox("Reference Isotherms (T₁, T₂)", key="pv_show_isotherms")
            log_proc_btn = st.button("Log P–V Process to History", key="pv_log_proc", width="stretch")

        with right_col:
            try:
                res = simulate_pv_process(
                    process_type=proc_type,
                    n_mol=n_mol,
                    t1_k=t1_k,
                    v1_m3=v1_m3,
                    v2_m3=v2_m3,
                    t2_k_isochoric=t2_iso_k,
                    polytropic_k=poly_k,
                    gas_formula=gas_key if show_vdw else None,
                )

                if log_proc_btn:
                    log_calc_fn(
                        "P–V Process Lab",
                        f"{proc_type} ({gas_key}): W={res.boundary_work_j / 1000.0:+.3f} kJ, T₂={res.t2_k:.1f} K",
                    )
                    st.rerun()

                m1, m2, m3, m4 = st.columns(4)
                m1.metric("P₁ (bar)", f"{res.p1_pa / 1e5:.3f}")
                m2.metric("P₂ (bar)", f"{res.p2_pa / 1e5:.3f}")
                m3.metric("T₂ (K)", f"{res.t2_k:.1f}")
                m4.metric("Work W (kJ)", f"{res.boundary_work_j / 1000.0:+.3f}")

                v_liters = [v * 1000.0 for v in res.volume_m3]
                p_ideal_bar = [p / 1e5 for p in res.pressure_ideal_pa]

                fig = go.Figure()

                # Background reference isotherms at T1 and T2
                if show_isotherms and proc_type != "isochoric":
                    v_min_plot = min(res.v1_m3, res.v2_m3)
                    v_max_plot = max(res.v1_m3, res.v2_m3)
                    v_ref = [v_min_plot + i * (v_max_plot - v_min_plot) / 50 for i in range(51)]
                    vl_ref = [v * 1000.0 for v in v_ref]
                    for label, t_ref, col in (
                        (f"Ref Isotherm T₁={res.t1_k:.0f} K", res.t1_k, "rgba(125, 150, 175, 0.55)"),
                        (f"Ref Isotherm T₂={res.t2_k:.0f} K", res.t2_k, "rgba(201, 154, 78, 0.55)"),
                    ):
                        p_ref = [(n_mol * GAS_CONSTANT * t_ref) / (v * 1e5) for v in v_ref]
                        fig.add_trace(
                            go.Scatter(
                                x=vl_ref,
                                y=p_ref,
                                name=label,
                                line=dict(color=col, width=1.6, dash="dash"),
                            )
                        )

                # Main ideal-gas process curve with shaded ∫PdV area
                fig.add_trace(
                    go.Scatter(
                        x=v_liters,
                        y=p_ideal_bar,
                        name="Ideal Gas Process (Z = 1.0)",
                        line=dict(color="#B4835A", width=3.0),
                        fill="tozeroy" if proc_type != "isochoric" else None,
                        fillcolor="rgba(180, 131, 90, 0.12)",
                        hovertemplate="V = %{x:.3f} L<br>P = %{y:.3f} bar<extra></extra>",
                    )
                )

                # Optional van der Waals real-gas overlay
                if show_vdw and res.pressure_vdw_pa is not None:
                    p_vdw_bar = [p / 1e5 for p in res.pressure_vdw_pa]
                    fig.add_trace(
                        go.Scatter(
                            x=v_liters,
                            y=p_vdw_bar,
                            name=f"Real Gas vdW ({gas_key})",
                            line=dict(color="#6F8E72", width=2.4, dash="dot"),
                            hovertemplate="V = %{x:.3f} L<br>P_vdW = %{y:.3f} bar<extra></extra>",
                        )
                    )

                # State 1 & State 2 markers
                if proc_type == "isochoric":
                    pos_1 = "bottom center" if res.p1_pa <= res.p2_pa else "top center"
                    pos_2 = "top center" if res.p1_pa <= res.p2_pa else "bottom center"
                else:
                    pos_1 = "top right" if res.v1_m3 <= res.v2_m3 else "top left"
                    pos_2 = "top left" if res.v1_m3 <= res.v2_m3 else "top right"
                fig.add_trace(
                    go.Scatter(
                        x=[res.v1_m3 * 1000.0, res.v2_m3 * 1000.0],
                        y=[res.p1_pa / 1e5, res.p2_pa / 1e5],
                        mode="markers+text",
                        text=["State 1", "State 2"],
                        textposition=[pos_1, pos_2],
                        name="Endpoint States",
                        marker=dict(color=["#7D8B97", "#AA8154"], size=10, line=dict(width=1.5, color="#151413")),
                    )
                )

                v_span = (max(res.v1_m3, res.v2_m3) - min(res.v1_m3, res.v2_m3)) * 1000.0
                if v_span < 1e-6:
                    v_pad = max(0.05, res.v1_m3 * 1000.0 * 0.25)
                else:
                    v_pad = v_span * 0.08
                p_all = list(p_ideal_bar) + ([p / 1e5 for p in res.pressure_vdw_pa] if (show_vdw and res.pressure_vdw_pa) else [])
                p_max_bar = max(p_all) if p_all else 10.0
                apply_editorial_plotly_layout(
                    fig,
                    title=f"P-V Process Diagram · {proc_type.title()} ({'Expansion W > 0' if res.boundary_work_j > 0 else 'Compression W < 0' if res.boundary_work_j < 0 else 'Zero Work W = 0'})",
                    xaxis_title="Volume, V (Liters)",
                    yaxis_title="Absolute Pressure, P (bar)",
                    height=445,
                    margin=dict(l=14, r=16, t=54, b=110),
                    legend_bottom=True,
                    theme_mode=theme_mode,
                )
                fig.update_xaxes(range=[min(res.v1_m3, res.v2_m3) * 1000.0 - v_pad, max(res.v1_m3, res.v2_m3) * 1000.0 + v_pad])
                fig.update_yaxes(range=[0, p_max_bar * 1.22])
                st.plotly_chart(
                    fig,
                    width="stretch",
                    theme=None,
                    config={"displaylogo": False, "responsive": True},
                    key="pv_process_chart",
                )

                # Secondary compressibility factor diagnostic when vdW is active
                if show_vdw and res.compressibility_z_vdw is not None:
                    z1 = res.compressibility_z_vdw[0]
                    z2 = res.compressibility_z_vdw[-1]
                    spec = REAL_GASES[gas_key]
                    st.info(
                        f"**van der Waals Real-Gas Check ({spec.formula}, {spec.source}):** "
                        f"Tc = {spec.tc_k} K, Pc = {spec.pc_pa / 1e5:.2f} bar · "
                        f"Z₁ = **{z1:.4f}**, Z₂ = **{z2:.4f}** "
                        + (
                            f"· Isothermal vdW Work = **{res.vdw_isothermal_work_j / 1000.0:+.3f} kJ**"
                            if res.vdw_isothermal_work_j is not None
                            else ""
                        )
                    )

                st.caption(
                    "Sign convention: W = ∫ P dV > 0 for expansion work done BY gas; W < 0 for compression work done ON gas. "
                    "van der Waals EOS captures qualitative attraction/repulsion deviation from Z = 1 (not accurate inside two-phase saturation domes)."
                )

                # Step-by-step student walkthrough with stacked vertical equations
                if proc_type == "isothermal":
                    path_law_html = "T₁ = T₂ (PV = nRT = const)"
                    work_eq_html = (
                        f"W = n R T₁ ln({frac('V₂', 'V₁')}) = "
                        f"({n_mol:.3g})({GAS_CONSTANT:.4f})({res.t1_k:.1f}) ln({frac(f'{res.v2_m3:.5g}', f'{res.v1_m3:.5g}')}) = {res.boundary_work_j:,.1f} J"
                    )
                elif proc_type == "isobaric":
                    path_law_html = f"P₂ = P₁ = {res.p1_pa:,.1f} Pa, &nbsp; T₂ = T₁ · {frac('V₂', 'V₁')}"
                    work_eq_html = f"W = P₁ (V₂ - V₁) = ({res.p1_pa:,.1f})({res.v2_m3:.5g} - {res.v1_m3:.5g}) = {res.boundary_work_j:,.1f} J"
                elif proc_type == "isochoric":
                    path_law_html = f"V₂ = V₁ = {res.v1_m3:.5g} m³, &nbsp; P₂ = P₁ · {frac('T₂', 'T₁')}"
                    work_eq_html = "W = ∫ P dV = 0 J (rigid volume: dV = 0)"
                else:
                    path_law_html = f"P V^{poly_k:.2f} = const &nbsp; → &nbsp; T₂ = T₁ · ({frac('V₁', 'V₂')})^{poly_k - 1:.2f}"
                    if abs(poly_k - 1.0) < 1e-6:
                        work_eq_html = f"Since k = 1: W = n R T₁ ln({frac('V₂', 'V₁')}) = {res.boundary_work_j:,.1f} J"
                    else:
                        work_eq_html = (
                            f"W = {frac('P₂V₂ - P₁V₁', '1 - k')} = "
                            f"{frac(f'({res.p2_pa:,.1f})({res.v2_m3:.5g}) - ({res.p1_pa:,.1f})({res.v1_m3:.5g})', f'1 - {poly_k:.2f}')} = {res.boundary_work_j:,.1f} J"
                        )

                pv_steps = [
                    {
                        "step": "1",
                        "title": "Initial & Final Thermodynamic States (Ideal Gas EOS)",
                        "formula_html": f"P₁ = {frac('n R T₁', 'V₁')} &nbsp; | &nbsp; {path_law_html}",
                        "detail": (
                            f"At V₁ = {res.v1_m3*1000:.3f} L and T₁ = {res.t1_k:.1f} K: P₁ = {res.p1_pa/1e5:.3f} bar ({res.p1_pa:,.0f} Pa). "
                            f"Following the {proc_type} constraint reaches State 2: V₂ = {res.v2_m3*1000:.3f} L, T₂ = {res.t2_k:.1f} K, P₂ = {res.p2_pa/1e5:.3f} bar."
                        ),
                    },
                    {
                        "step": "2",
                        "title": "Analytical Boundary Work Integral (Area Under Curve)",
                        "formula_html": work_eq_html,
                        "detail": (
                            f"Converting Joules to kilojoules gives W = {res.boundary_work_j / 1000.0:+.3f} kJ. "
                            + ("Since volume increased (W > 0), work is delivered by the expanding gas." if res.boundary_work_j > 0 else "Since volume decreased (W < 0), external compression work is done on the gas." if res.boundary_work_j < 0 else "No boundary movement occurs at constant volume, so shaftless boundary work is zero.")
                        ),
                    },
                ]
                if show_vdw and res.compressibility_z_vdw is not None:
                    pv_steps.append(
                        {
                            "step": "3",
                            "title": f"Real-Gas Deviation Check ({gas_key} van der Waals EOS)",
                            "formula_html": f"P = {frac('R T', 'Vₘ - b')} - {frac('a', 'Vₘ²')} &nbsp; | &nbsp; Z = {frac('P V', 'n R T')}",
                            "detail": (
                                f"Using NIST critical constants for {gas_key}, compressibility shifts from Z₁ = {res.compressibility_z_vdw[0]:.4f} "
                                f"to Z₂ = {res.compressibility_z_vdw[-1]:.4f} (Z < 1 reflects intermolecular attraction; Z > 1 shows finite-volume repulsion)."
                            ),
                        }
                    )
                render_solution_steps(
                    f"How to Solve This {proc_type.title()} Process",
                    pv_steps,
                    takeaway="Notice how shaded area beneath the P-V curve physically equals the boundary work W = ∫ P dV.",
                )
            except (PVProcessError, TypeError, ValueError) as exc:
                st.error(f"Invalid P–V parameters: {exc}")

    # ==============================================================
    # MODE 2: CLOSED THERMODYNAMIC CYCLES (CARNOT / OTTO)
    # ==============================================================
    else:
        with left_col:
            st.markdown('<div class="tf-section-bar"><span>Cycle Parameters</span><span class="sub">Closed Loop</span></div>', unsafe_allow_html=True)
            cycle_type = st.selectbox("Cycle Type", ["Carnot Cycle", "Ideal Otto Cycle"], key="pv_cycle_type")
            cyc_n = st.number_input("Working Gas Amount, n (mol)", min_value=0.1, max_value=50.0, step=0.5, key="pv_cyc_n")
            cyc_gamma = st.slider("Heat Capacity Ratio (γ)", 1.15, 1.67, step=0.01, key="pv_cyc_gamma")

            if cycle_type == "Carnot Cycle":
                th = st.slider("Hot Reservoir T_H (K)", 400.0, 2000.0, step=25.0, key="pv_carnot_th")
                tc = st.slider("Cold Reservoir T_C (K)", 150.0, 800.0, step=25.0, key="pv_carnot_tc")
                c_v1 = st.number_input("State 1 Volume V₁ (m³)", min_value=0.001, max_value=0.5, format="%.4f", step=0.002, key="pv_carnot_v1")
                c_v2 = st.number_input("State 2 Volume V₂ (m³)", min_value=0.002, max_value=0.8, format="%.4f", step=0.002, key="pv_carnot_v2")
                st.latex(r"\gamma = \frac{C_p}{C_v}, \qquad \eta_{\mathrm{Carnot}} = 1 - \frac{T_C}{T_H}")
            else:
                o_t1 = st.slider("Intake Temp T₁ (K)", 250.0, 600.0, step=10.0, key="pv_otto_t1")
                o_v1 = st.number_input("BDC Cylinder Volume V₁ (m³)", min_value=0.002, max_value=0.5, format="%.4f", step=0.002, key="pv_otto_v1")
                o_r = st.slider("Compression Ratio (r)", 4.0, 14.0, step=0.5, key="pv_otto_r")
                o_t3 = st.slider("Peak Temp T₃ (K)", 900.0, 2600.0, step=50.0, key="pv_otto_t3")
                st.latex(r"\gamma = \frac{C_p}{C_v}, \qquad r = \frac{V_1}{V_2}")

        with right_col:
            try:
                if cycle_type == "Carnot Cycle":
                    cyc = simulate_carnot_cycle(cyc_n, th, tc, c_v1, c_v2, gamma=cyc_gamma)
                else:
                    cyc = simulate_otto_cycle(cyc_n, o_t1, o_v1, o_r, o_t3, gamma=cyc_gamma)

                c1, c2, c3 = st.columns(3)
                c1.metric("Net Work (kJ)", f"{cyc.net_work_j / 1000.0:.3f}")
                c2.metric("Heat In Q (kJ)", f"{cyc.heat_added_j / 1000.0:.3f}")
                c3.metric("Efficiency η (%)", f"{cyc.thermal_efficiency * 100.0:.2f}%")

                vl = [v * 1000.0 for v in cyc.volume_loop_m3]
                pb = [p / 1e5 for p in cyc.pressure_loop_pa]
                fig_c = go.Figure()
                fig_c.add_trace(
                    go.Scatter(
                        x=vl,
                        y=pb,
                        fill="toself",
                        fillcolor="rgba(180, 131, 90, 0.14)",
                        line=dict(color="#B4835A", width=3),
                        name=cyc.cycle_name,
                    )
                )
                state_positions = (
                    ["bottom left", "middle right", "top right", "top left"]
                    if cycle_type == "Ideal Otto Cycle"
                    else ["top right", "top left", "bottom left", "bottom right"]
                )
                fig_c.add_trace(
                    go.Scatter(
                        x=[s["V_m3"] * 1000.0 for s in cyc.states],
                        y=[s["P_pa"] / 1e5 for s in cyc.states],
                        mode="markers+text",
                        text=[f"S{int(s['state'])} ({s['T_k']:.0f}K)" for s in cyc.states],
                        textposition=state_positions,
                        name="Cycle States",
                        marker=dict(color="#6F8E72", size=10, line=dict(width=1.5, color="#151413")),
                    )
                )
                apply_editorial_plotly_layout(
                    fig_c,
                    title=f"{cyc.cycle_name} · W_net = {cyc.net_work_j / 1000.0:.2f} kJ",
                    xaxis_title="Volume, V (Liters)",
                    yaxis_title="Absolute Pressure, P (bar)",
                    height=430,
                    margin=dict(l=14, r=16, t=54, b=88),
                    legend_bottom=True,
                    theme_mode=theme_mode,
                )
                v_loop_min = min(vl) if vl else 0.0
                v_loop_max = max(vl) if vl else 25.0
                v_loop_span = max(1e-3, v_loop_max - v_loop_min)
                fig_c.update_xaxes(range=[v_loop_min - v_loop_span * 0.08, v_loop_max + v_loop_span * 0.12])
                p_loop_max = max(pb) if pb else 10.0
                fig_c.update_yaxes(range=[-p_loop_max * 0.11, p_loop_max * 1.24])
                st.plotly_chart(
                    fig_c,
                    width="stretch",
                    theme=None,
                    config={"displaylogo": False, "responsive": True},
                    key="pv_cycle_chart",
                )

                state_df = pd.DataFrame(
                    [
                        {
                            "State": f"State {int(s['state'])}",
                            "Volume (L)": round(s["V_m3"] * 1000.0, 3),
                            "Pressure (bar)": round(s["P_pa"] / 1e5, 3),
                            "Temperature (K)": round(s["T_k"], 1),
                        }
                        for s in cyc.states
                    ]
                )
                st.dataframe(state_df, width="stretch", hide_index=True)
                st.caption("Assumptions: " + " ".join(cyc.assumptions))

                if cycle_type == "Carnot Cycle":
                    cyc_steps = [
                        {
                            "step": "1",
                            "title": "Reversible Carnot Legs (2 Isothermal + 2 Adiabatic)",
                            "formula_html": (
                                f"1→2 Isothermal Heat In (Q_H = n R T_H ln({frac('V₂', 'V₁')})) &nbsp; | &nbsp; "
                                "2→3 Adiabatic (T V^(γ-1) = const) &nbsp; | &nbsp; 3→4 Isothermal Reject (T_C) &nbsp; | &nbsp; 4→1 Adiabatic"
                            ),
                            "detail_html": (
                                f"Gas absorbs heat Q_H = n R T_H ln({ufrac('V₂', 'V₁')}) = {cyc.heat_added_j/1000.0:.3f} kJ at T_H = {th:.0f} K, "
                                f"then expands isentropically until T drops to T_C = {tc:.0f} K."
                            ),
                        },
                        {
                            "step": "2",
                            "title": "Net Cycle Work & Carnot Efficiency Limit",
                            "formula_html": (
                                f"η_Carnot = 1 - {frac('T_C', 'T_H')} = 1 - {frac(f'{tc:.1f}', f'{th:.1f}')} = {cyc.thermal_efficiency * 100.0:.2f}%, &nbsp; "
                                f"W_net = η Q_H = {cyc.net_work_j / 1000.0:.3f} kJ"
                            ),
                            "detail": "No heat engine operating between the same two reservoirs can exceed Carnot thermal efficiency.",
                        },
                    ]
                else:
                    cyc_steps = [
                        {
                            "step": "1",
                            "title": "Otto Compression & Constant-Volume Combustion",
                            "formula_html": f"T₂ = T₁ r^(γ-1) = {cyc.states[1]['T_k']:.1f} K, &nbsp; r = {frac('V₁', 'V₂')} = {o_r:.1f}, &nbsp; Q_in = n C_v (T₃ - T₂) = {cyc.heat_added_j/1000.0:.3f} kJ",
                            "detail": (
                                f"With compression ratio r = {o_r:.1f} and γ = {cyc_gamma:.2f}, mixture heats during 2→3 combustion to peak T₃ = {o_t3:.0f} K before power stroke 3→4."
                            ),
                        },
                        {
                            "step": "2",
                            "title": "Air-Standard Otto Efficiency & Net Work",
                            "formula_html": (
                                f"η_Otto = 1 - {frac('1', 'r^(γ-1)')} = 1 - {frac('1', f'{o_r:.1f}^({cyc_gamma:.2f}-1)')} = {cyc.thermal_efficiency * 100.0:.2f}%, &nbsp; "
                                f"W_net = η_Otto × Q_in = {cyc.net_work_j / 1000.0:.3f} kJ"
                            ),
                            "detail": "Enclosed area inside the P-V loop equals net work output W_net over one complete cycle.",
                        },
                    ]
                render_solution_steps(
                    f"How to Solve This {cyc.cycle_name}",
                    cyc_steps,
                    takeaway="By the First Law around a closed loop (ΔU = 0), the enclosed loop area equalizes net work W_net = Q_in - Q_out.",
                )
            except (PVProcessError, TypeError, ValueError) as exc:
                st.error(f"Invalid cycle parameters: {exc}")

from datetime import datetime
import streamlit as st

from thermoforge.core.units import (
    UNITS,
    UnitConversionError,
    convert,
)

from thermoforge.calculators.ideal_gas import (
    IdealGasError,
    calculate_amount,
    calculate_pressure,
    calculate_temperature,
    calculate_volume,
)


# ============================================================
# PAGE CONFIGURATION & STATE INITIALIZATION
# ============================================================

st.set_page_config(
    page_title="ThermoForge | Scientific Computing",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "calc_history" not in st.session_state:
    st.session_state["calc_history"] = []


# ============================================================
# HELPER UTILITIES & METADATA
# ============================================================

DIMENSIONAL_SYMBOLS = {
    "length": "L",
    "mass": "M",
    "time": "T",
    "pressure": "M · L⁻¹ · T⁻²",
    "energy": "M · L² · T⁻²",
    "power": "M · L² · T⁻³",
    "temperature": "Θ",
}


def render_html(html_str: str) -> None:
    """Merender HTML dengan aman tanpa memicu bug code-block Markdown Streamlit."""
    cleaned = "\n".join(
        line.strip() for line in html_str.strip().splitlines() if line.strip()
    )
    st.markdown(cleaned, unsafe_allow_html=True)


def navigate_to(target_page: str) -> None:
    """Callback aman untuk navigasi halaman."""
    st.session_state["main_navigation"] = target_page


def log_calculation(module_name: str, expression: str) -> None:
    """Menyimpan riwayat perhitungan ke sidebar."""
    timestamp = datetime.now().strftime("%H:%M")
    st.session_state["calc_history"].insert(
        0, {"time": timestamp, "mod": module_name, "expr": expression}
    )
    st.session_state["calc_history"] = st.session_state["calc_history"][:6]


def apply_gas_preset(p_val: float, v_val: float, t_val: float, n_val: float) -> None:
    """Mengisi nilai preset kondisi standar ke seluruh input Ideal Gas."""
    st.session_state["pressure_amount"] = n_val
    st.session_state["pressure_temperature"] = t_val
    st.session_state["pressure_volume"] = v_val

    st.session_state["volume_amount"] = n_val
    st.session_state["volume_temperature"] = t_val
    st.session_state["volume_pressure"] = p_val

    st.session_state["temperature_pressure"] = p_val
    st.session_state["temperature_volume"] = v_val
    st.session_state["temperature_amount"] = n_val

    st.session_state["amount_pressure"] = p_val
    st.session_state["amount_volume"] = v_val
    st.session_state["amount_temperature"] = t_val


# ============================================================
# DESIGN SYSTEM (TIMES NEW ROMAN & DARK-BLACK / ALL-WHITE TEXT)
# ============================================================

render_html(
    """
    <style>
        :root {
            --tf-bg: #000000;
            --tf-sidebar: #080808;
            --tf-panel: #111111;
            --tf-panel-alt: #1a1a1a;
            --tf-border: #444444;
            --tf-border-hover: #ffffff;
            --tf-text: #ffffff;
            --tf-muted: #b0b0b0;
            --tf-serif: 'Times New Roman', Times, Georgia, serif;
        }

        /* 1. Global Typography: Times New Roman & Putih */
        html, body, .stApp,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li,
        [data-testid="stWidgetLabel"] p,
        [data-testid="stCaptionContainer"] p,
        div[data-baseweb="select"] span,
        div[data-baseweb="input"] input,
        .stButton > button,
        h1, h2, h3, h4,
        [data-testid="stMarkdownContainer"] h1,
        [data-testid="stMarkdownContainer"] h2,
        [data-testid="stMarkdownContainer"] h3 {
            font-family: var(--tf-serif) !important;
            color: var(--tf-text) !important;
        }

        /* 2. Background Hitam Total */
        .stApp {
            background-color: var(--tf-bg);
            color: var(--tf-text);
        }

        .block-container {
            max-width: 1340px;
            padding-top: 3.6rem !important;
            padding-bottom: 4rem !important;
        }

        /* 3. Sidebar Styling */
        [data-testid="stSidebar"] {
            background: var(--tf-sidebar);
            border-right: 1px solid var(--tf-border);
        }

        [data-testid="stSidebar"] .stRadio > div[role="radiogroup"] {
            gap: 0.3rem;
        }

        [data-testid="stSidebar"] .stRadio > div[role="radiogroup"] > label {
            padding: 0.6rem 0.9rem;
            border-radius: 4px;
            border: 1px solid transparent;
            font-size: 1rem;
            color: var(--tf-text) !important;
            transition: all 150ms ease;
        }

        [data-testid="stSidebar"] .stRadio > div[role="radiogroup"] > label:hover {
            background: rgba(255, 255, 255, 0.08);
            border-color: var(--tf-border);
        }

        [data-testid="stSidebar"] .stRadio > div[role="radiogroup"] > label:has(input:checked) {
            background: #ffffff;
            color: #000000 !important;
            border-color: #ffffff;
            font-weight: bold;
        }

        [data-testid="stSidebar"] .stRadio > div[role="radiogroup"] > label:has(input:checked) * {
            color: #000000 !important;
        }

        /* Brand Box */
        .tf-brand-box {
            padding: 0.9rem 1.05rem;
            background: var(--tf-panel);
            border: 1px solid var(--tf-border);
            border-radius: 4px;
            margin-bottom: 1.4rem;
        }

        .tf-brand-title {
            font-size: 1.35rem;
            font-weight: bold;
            letter-spacing: 0.05em;
            color: #ffffff;
        }

        .tf-brand-sub {
            font-size: 0.85rem;
            color: var(--tf-muted);
            margin-top: 0.2rem;
            font-style: italic;
        }

        /* 4. Top Reference Bar */
        .tf-topbar {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            background: var(--tf-panel);
            border: 1px solid var(--tf-border);
            border-radius: 4px;
            padding: 0.7rem 1.15rem;
            margin-bottom: 1.75rem;
            font-size: 0.9rem;
            gap: 0.75rem;
        }

        .tf-topbar-group {
            display: flex;
            align-items: center;
            gap: 1.25rem;
            flex-wrap: wrap;
        }

        .tf-topbar-item {
            color: var(--tf-muted);
            display: flex;
            align-items: center;
            gap: 0.4rem;
        }

        .tf-topbar-item strong {
            color: var(--tf-text);
            font-weight: bold;
        }

        .tf-topbar-val {
            font-size: 0.88rem;
            color: var(--tf-text);
            background: var(--tf-panel-alt);
            padding: 0.15rem 0.45rem;
            border: 1px solid var(--tf-border);
            border-radius: 3px;
        }

        .tf-dot {
            width: 7px;
            height: 7px;
            background: #ffffff;
            border-radius: 50%;
        }

        /* 5. Page Header */
        .tf-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            flex-wrap: wrap;
            gap: 1rem;
            padding-bottom: 1.2rem;
            margin-bottom: 1.5rem;
            border-bottom: 2px solid var(--tf-border);
        }

        .tf-eyebrow {
            font-size: 0.85rem;
            font-weight: bold;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--tf-muted);
            margin-bottom: 0.3rem;
        }

        .tf-title {
            font-size: 2.1rem;
            font-weight: bold;
            margin: 0;
            line-height: 1.2;
            color: #ffffff;
        }

        .tf-subtitle {
            color: var(--tf-muted);
            font-size: 1.05rem;
            margin: 0.35rem 0 0 0;
            font-style: italic;
        }

        .tf-badge {
            font-size: 0.88rem;
            color: var(--tf-text);
            background: var(--tf-panel-alt);
            border: 1px solid var(--tf-border);
            padding: 0.4rem 0.8rem;
            border-radius: 4px;
            white-space: nowrap;
        }

        /* 6. Cards & Section Bars */
        .tf-card {
            background: var(--tf-panel);
            border: 1px solid var(--tf-border);
            border-radius: 4px;
            padding: 1.4rem;
            margin-bottom: 0.85rem;
            transition: border-color 160ms ease;
        }

        .tf-card:hover {
            border-color: var(--tf-border-hover);
        }

        .tf-card-head {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.85rem;
        }

        .tf-card-tag {
            font-size: 0.82rem;
            font-weight: bold;
            color: var(--tf-text);
            background: var(--tf-panel-alt);
            border: 1px solid var(--tf-border);
            padding: 0.2rem 0.5rem;
            border-radius: 3px;
        }

        .tf-card h3 {
            font-size: 1.3rem;
            font-weight: bold;
            margin: 0 0 0.45rem 0;
            color: #ffffff;
        }

        .tf-card p {
            color: var(--tf-muted);
            font-size: 1rem;
            line-height: 1.6;
            margin: 0 0 1.1rem 0;
        }

        .tf-card-meta {
            display: flex;
            gap: 1.5rem;
            padding-top: 0.85rem;
            border-top: 1px solid var(--tf-border);
            font-size: 0.9rem;
            color: var(--tf-muted);
        }

        .tf-card-meta strong {
            color: var(--tf-text);
            display: block;
            font-size: 0.95rem;
            margin-top: 0.1rem;
        }

        .tf-section-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: var(--tf-panel-alt);
            border: 1px solid var(--tf-border);
            padding: 0.6rem 1rem;
            border-radius: 4px;
            margin-bottom: 1rem;
            font-size: 0.95rem;
            font-weight: bold;
            color: var(--tf-text);
        }

        .tf-section-bar span.sub {
            font-weight: normal;
            font-size: 0.88rem;
            color: var(--tf-muted);
            font-style: italic;
        }

        /* 7. Table Styling */
        .tf-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.95rem;
            background: var(--tf-panel);
            border: 1px solid var(--tf-border);
            border-radius: 4px;
            overflow: hidden;
        }

        .tf-table th {
            background: var(--tf-panel-alt);
            color: var(--tf-text);
            text-align: left;
            padding: 0.65rem 1rem;
            font-size: 0.88rem;
            font-weight: bold;
            border-bottom: 2px solid var(--tf-border);
        }

        .tf-table td {
            padding: 0.6rem 1rem;
            border-bottom: 1px solid var(--tf-border);
            color: var(--tf-text);
        }

        .tf-table tr.active td {
            background: #262626;
            font-weight: bold;
            color: #ffffff;
        }

        /* 8. History Item in Sidebar */
        .tf-hist-item {
            background: var(--tf-panel);
            border: 1px solid var(--tf-border);
            border-radius: 4px;
            padding: 0.55rem 0.75rem;
            margin-bottom: 0.45rem;
            font-size: 0.88rem;
        }

        .tf-hist-top {
            display: flex;
            justify-content: space-between;
            color: var(--tf-muted);
            font-size: 0.78rem;
            margin-bottom: 0.2rem;
            font-style: italic;
        }

        .tf-hist-val {
            font-size: 0.88rem;
            color: var(--tf-text);
        }

        /* 9. Inputs, Metrics & Buttons */
        [data-testid="stMetric"] {
            background: var(--tf-panel);
            border: 1px solid var(--tf-border);
            border-radius: 4px;
            padding: 1rem 1.2rem;
        }

        [data-testid="stMetricLabel"] {
            font-size: 0.9rem;
            color: var(--tf-muted);
        }

        [data-testid="stMetricValue"] {
            color: #ffffff !important;
            font-weight: bold;
            font-size: 1.6rem !important;
        }

        div[data-baseweb="input"] > div,
        div[data-baseweb="select"] > div {
            background-color: var(--tf-panel) !important;
            border-color: var(--tf-border) !important;
            border-radius: 4px !important;
        }

        .stButton > button {
            border-radius: 4px;
            border: 1px solid var(--tf-border);
            background: var(--tf-panel-alt);
            color: var(--tf-text);
            font-size: 0.95rem;
            font-weight: bold;
            min-height: 2.6rem;
            transition: all 150ms ease;
        }

        .stButton > button:hover {
            border-color: #ffffff;
            background: #222222;
        }

        .stButton > button[kind="primary"] {
            background: #ffffff;
            color: #000000 !important;
            border-color: #ffffff;
        }

        .stButton > button[kind="primary"]:hover {
            background: #e0e0e0;
            color: #000000 !important;
        }

        /* Footer */
        .tf-footer {
            margin-top: 3.5rem;
            padding-top: 1.2rem;
            border-top: 1px solid var(--tf-border);
            color: var(--tf-muted);
            font-size: 0.88rem;
            display: flex;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 1rem;
            font-style: italic;
        }
    </style>
    """
)


# ============================================================
# SIDEBAR: NAVIGATION & CALCULATION LOG
# ============================================================

with st.sidebar:
    render_html(
        """
        <div class="tf-brand-box">
            <div class="tf-brand-title">ThermoForge</div>
            <div class="tf-brand-sub">Scientific Computing Environment v0.3</div>
        </div>
        """
    )

    st.caption("WORKSPACE DIRECTORY")

    page = st.radio(
        "Main navigation",
        [
            "Overview",
            "Unit Converter",
            "Ideal Gas Law",
            "Visualizer",
            "Documentation",
        ],
        format_func=lambda x: {
            "Overview": "Overview",
            "Unit Converter": "Unit Converter",
            "Ideal Gas Law": "Ideal Gas Solver",
            "Visualizer": "P–V Visualizer",
            "Documentation": "Documentation",
        }.get(x, x),
        label_visibility="collapsed",
        key="main_navigation",
    )

    st.markdown("---")
    st.caption("CALCULATION HISTORY")

    if not st.session_state["calc_history"]:
        render_html(
            """
            <div style="font-size: 0.85rem; color: var(--tf-muted); padding: 0.75rem; border: 1px dashed var(--tf-border); border-radius: 4px; font-style: italic;">
                No history recorded. Execute a calculation to log items.
            </div>
            """
        )
    else:
        for item in st.session_state["calc_history"]:
            render_html(
                f"""
                <div class="tf-hist-item">
                    <div class="tf-hist-top">
                        <span>{item['mod']}</span>
                        <span>{item['time']}</span>
                    </div>
                    <div class="tf-hist-val">{item['expr']}</div>
                </div>
                """
            )
        if st.button("Clear History", use_container_width=True, key="clear_tape"):
            st.session_state["calc_history"] = []
            st.rerun()


# ============================================================
# TOP REFERENCE BAR
# ============================================================

render_html(
    """
    <div class="tf-topbar">
        <div class="tf-topbar-group">
            <span class="tf-topbar-item"><span class="tf-dot"></span><strong>System Status: Active</strong></span>
            <span class="tf-topbar-item">Standard: <strong>SI / NIST</strong></span>
        </div>
        <div class="tf-topbar-group">
            <span class="tf-topbar-item">Gas Constant (R) <span class="tf-topbar-val">8.31446 J/(mol·K)</span></span>
            <span class="tf-topbar-item">Standard Temp <span class="tf-topbar-val">273.15 K</span></span>
            <span class="tf-topbar-item">Standard Pressure <span class="tf-topbar-val">101,325 Pa</span></span>
        </div>
    </div>
    """
)


def page_header(eyebrow: str, title: str, description: str, badge: str = "") -> None:
    badge_html = f'<div class="tf-badge">{badge}</div>' if badge else ""
    render_html(
        f"""
        <div class="tf-header">
            <div>
                <div class="tf-eyebrow">{eyebrow}</div>
                <h1 class="tf-title">{title}</h1>
                <p class="tf-subtitle">{description}</p>
            </div>
            {badge_html}
        </div>
        """
    )


# ============================================================
# PAGE 1: OVERVIEW
# ============================================================

if page == "Overview":

    page_header(
        "Scientific Computing Environment",
        "Engineering Workbench",
        "Select a calculation module below or inspect supported dimensional classes.",
        badge="Release v0.3",
    )

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        render_html(
            f"""
            <div class="tf-card">
                <div class="tf-card-head">
                    <span class="tf-card-tag">Module 01</span>
                </div>
                <h3>Engineering Unit Converter</h3>
                <p>
                    Convert physical quantities across length, mass, time, pressure,
                    energy, power, and temperature with automatic multi-unit comparison.
                </p>
                <div class="tf-card-meta">
                    <div>Registered Units<strong>{len(UNITS)} Symbols</strong></div>
                    <div>Coverage<strong>7 Physical Dimensions</strong></div>
                </div>
            </div>
            """
        )
        st.button(
            "Open Unit Converter →",
            key="overview_open_units",
            use_container_width=True,
            on_click=navigate_to,
            args=("Unit Converter",),
        )

    with col2:
        render_html(
            """
            <div class="tf-card">
                <div class="tf-card-head">
                    <span class="tf-card-tag">Module 02</span>
                </div>
                <h3>Ideal Gas State Solver</h3>
                <p>
                    Calculate pressure, volume, temperature, or molar amount using
                    PV = nRT with built-in standard reference presets (STP, NTP, SATP).
                </p>
                <div class="tf-card-meta">
                    <div>State Equation<strong>PV = nRT</strong></div>
                    <div>Solver Modes<strong>4 Explicit Variables</strong></div>
                </div>
            </div>
            """
        )
        st.button(
            "Open Ideal Gas Solver →",
            key="overview_open_gas",
            use_container_width=True,
            on_click=navigate_to,
            args=("Ideal Gas Law",),
        )

    st.markdown("<br>", unsafe_allow_html=True)

    render_html(
        """
        <div class="tf-section-bar">
            <span>Supported Physical Dimensions</span>
            <span class="sub">SI Dimensional Basis & Registered Symbols</span>
        </div>
        """
    )

    dim_rows = ""
    for dim in sorted({u.dimension for u in UNITS.values()}):
        symbols = ", ".join(s for s, u in UNITS.items() if u.dimension == dim)
        dim_code = DIMENSIONAL_SYMBOLS.get(dim, "—")
        dim_rows += f"""
        <tr>
            <td style="font-weight: bold;">{dim.title()}</td>
            <td>[{dim_code}]</td>
            <td>{symbols}</td>
        </tr>
        """

    render_html(
        f"""
        <table class="tf-table">
            <thead>
                <tr>
                    <th>Physical Quantity</th>
                    <th>Dimensional Symbol</th>
                    <th>Available Units</th>
                </tr>
            </thead>
            <tbody>
                {dim_rows}
            </tbody>
        </table>
        """
    )


# ============================================================
# PAGE 2: UNIT CONVERTER
# ============================================================

elif page == "Unit Converter":

    dimensions = sorted({unit.dimension for unit in UNITS.values()})
    selected_dimension = st.session_state.get("unit_dimension", dimensions[0])
    dim_symbol = DIMENSIONAL_SYMBOLS.get(selected_dimension, "—")

    page_header(
        "Module 01 · Dimensional Scaler",
        "Engineering Unit Converter",
        "Convert quantities with dimensional validation and simultaneous multi-unit readout.",
        badge=f"Dimension: [{dim_symbol}]",
    )

    left_col, right_col = st.columns([1.1, 1], gap="large")

    with left_col:
        render_html(
            """
            <div class="tf-section-bar">
                <span>Conversion Parameters</span>
                <span class="sub">Input & Target</span>
            </div>
            """
        )

        selected_dimension = st.selectbox(
            "Physical Quantity",
            dimensions,
            format_func=lambda item: f"{item.title()}  [{DIMENSIONAL_SYMBOLS.get(item, '')}]",
            key="unit_dimension",
        )

        available_units = [
            symbol
            for symbol, unit in UNITS.items()
            if unit.dimension == selected_dimension
        ]

        c1, c2 = st.columns(2)
        with c1:
            from_unit = st.selectbox("From Unit", available_units, key="unit_from")
        with c2:
            default_target = min(1, len(available_units) - 1)
            to_unit = st.selectbox(
                "To Unit",
                available_units,
                index=default_target,
                key="unit_to",
            )

        value = st.number_input(
            "Input Value",
            value=1.0,
            format="%.8g",
            key="unit_value",
        )

        convert_btn = st.button(
            "Save Result to History",
            type="primary",
            use_container_width=True,
            key="convert_button",
        )

        try:
            live_result = convert(value, from_unit, to_unit)
            if convert_btn:
                log_calculation(
                    "Unit Converter",
                    f"{value:.6g} {from_unit} = {live_result:.6g} {to_unit}",
                )
                st.rerun()

            st.markdown("<br>", unsafe_allow_html=True)
            m1, m2 = st.columns(2)
            with m1:
                st.metric(f"Converted Value ({to_unit})", f"{live_result:.8g}")
            with m2:
                st.metric("Scientific Notation", f"{live_result:.4e}")

        except (UnitConversionError, TypeError, ValueError) as exc:
            st.error(f"Conversion error: {exc}")

    with right_col:
        render_html(
            f"""
            <div class="tf-section-bar">
                <span>Equivalent Unit Spectrum</span>
                <span class="sub">{selected_dimension.title()}</span>
            </div>
            """
        )

        rows_html = ""
        for u_sym in available_units:
            try:
                conv_val = convert(value, from_unit, u_sym)
                row_class = "active" if u_sym == to_unit else ""
                marker = "Target" if u_sym == to_unit else ""
                rows_html += f"""
                <tr class="{row_class}">
                    <td>{u_sym}</td>
                    <td>{conv_val:.8g}</td>
                    <td>{conv_val:.3e}</td>
                    <td>{marker}</td>
                </tr>
                """
            except Exception:
                pass

        render_html(
            f"""
            <table class="tf-table">
                <thead>
                    <tr>
                        <th>Unit</th>
                        <th>Decimal Value</th>
                        <th>Scientific</th>
                        <th>Role</th>
                    </tr>
                </thead>
                <tbody>
                    {rows_html}
                </tbody>
            </table>
            """
        )


# ============================================================
# PAGE 3: IDEAL GAS LAW
# ============================================================

elif page == "Ideal Gas Law":

    page_header(
        "Module 02 · Equation of State",
        "Ideal Gas Law Solver",
        "Solve for pressure, volume, temperature, or molar amount using PV = nRT.",
        badge="PV = nRT",
    )

    render_html(
        """
        <div class="tf-section-bar">
            <span>Quick Reference Presets</span>
            <span class="sub">1-Click Standard Conditions</span>
        </div>
        """
    )

    pcol1, pcol2, pcol3, pcol4 = st.columns(4)
    with pcol1:
        st.button(
            "STP (273.15 K, 100 kPa)",
            use_container_width=True,
            on_click=apply_gas_preset,
            args=(100000.0, 0.022711, 273.15, 1.0),
        )
    with pcol2:
        st.button(
            "NTP (293.15 K, 101.3 kPa)",
            use_container_width=True,
            on_click=apply_gas_preset,
            args=(101325.0, 0.024055, 293.15, 1.0),
        )
    with pcol3:
        st.button(
            "SATP (298.15 K, 100 kPa)",
            use_container_width=True,
            on_click=apply_gas_preset,
            args=(100000.0, 0.024789, 298.15, 1.0),
        )
    with pcol4:
        st.button(
            "Furnace Zone (1800 K)",
            use_container_width=True,
            on_click=apply_gas_preset,
            args=(250000.0, 0.059864, 1800.0, 1.0),
        )

    st.markdown("<br>", unsafe_allow_html=True)

    target = st.selectbox(
        "Variable to Calculate",
        [
            "Pressure",
            "Volume",
            "Temperature",
            "Amount of substance",
        ],
        format_func=lambda x: {
            "Pressure": "Pressure (P)  —  P = nRT / V",
            "Volume": "Volume (V)  —  V = nRT / P",
            "Temperature": "Temperature (T)  —  T = PV / nR",
            "Amount of substance": "Amount of Substance (n)  —  n = PV / RT",
        }.get(x, x),
        key="gas_target",
    )

    if target == "Pressure":
        col1, col2, col3 = st.columns(3)
        with col1:
            amount = st.number_input(
                "Amount of substance, n (mol)",
                min_value=0.0,
                value=1.0,
                key="pressure_amount",
            )
        with col2:
            temperature = st.number_input(
                "Temperature, T (K)",
                min_value=0.0,
                value=273.15,
                key="pressure_temperature",
            )
        with col3:
            volume = st.number_input(
                "Volume, V (m³)",
                min_value=0.0,
                value=0.022414,
                format="%.8g",
                key="pressure_volume",
            )

        if st.button(
            "Calculate Pressure",
            type="primary",
            key="calculate_pressure_button",
            use_container_width=True,
        ):
            try:
                result = calculate_pressure(
                    amount_mol=amount,
                    temperature_k=temperature,
                    volume_m3=volume,
                )
                log_calculation("Ideal Gas (P)", f"P = {result:.6g} Pa")
                r1, r2, r3 = st.columns(3)
                with r1:
                    st.metric("Pressure (Pa)", f"{result:.8g} Pa")
                with r2:
                    st.metric("Pressure (kPa)", f"{result / 1000:.6g} kPa")
                with r3:
                    st.metric("Pressure (atm)", f"{result / 101325:.6g} atm")
            except (IdealGasError, TypeError, ValueError) as exc:
                st.error(f"Calculation error: {exc}")

    elif target == "Volume":
        col1, col2, col3 = st.columns(3)
        with col1:
            amount = st.number_input(
                "Amount of substance, n (mol)",
                min_value=0.0,
                value=1.0,
                key="volume_amount",
            )
        with col2:
            temperature = st.number_input(
                "Temperature, T (K)",
                min_value=0.0,
                value=273.15,
                key="volume_temperature",
            )
        with col3:
            pressure = st.number_input(
                "Absolute pressure, P (Pa)",
                min_value=0.0,
                value=101325.0,
                key="volume_pressure",
            )

        if st.button(
            "Calculate Volume",
            type="primary",
            key="calculate_volume_button",
            use_container_width=True,
        ):
            try:
                result = calculate_volume(
                    amount_mol=amount,
                    temperature_k=temperature,
                    pressure_pa=pressure,
                )
                log_calculation("Ideal Gas (V)", f"V = {result:.6g} m³")
                r1, r2, r3 = st.columns(3)
                with r1:
                    st.metric("Volume (m³)", f"{result:.8g} m³")
                with r2:
                    st.metric("Volume (Liters)", f"{result * 1000:.6g} L")
                with r3:
                    st.metric("Molar Volume (m³/mol)", f"{result / amount:.6g}")
            except (IdealGasError, TypeError, ValueError) as exc:
                st.error(f"Calculation error: {exc}")

    elif target == "Temperature":
        col1, col2, col3 = st.columns(3)
        with col1:
            pressure = st.number_input(
                "Absolute pressure, P (Pa)",
                min_value=0.0,
                value=101325.0,
                key="temperature_pressure",
            )
        with col2:
            volume = st.number_input(
                "Volume, V (m³)",
                min_value=0.0,
                value=0.022414,
                format="%.8g",
                key="temperature_volume",
            )
        with col3:
            amount = st.number_input(
                "Amount of substance, n (mol)",
                min_value=0.0,
                value=1.0,
                key="temperature_amount",
            )

        if st.button(
            "Calculate Temperature",
            type="primary",
            key="calculate_temperature_button",
            use_container_width=True,
        ):
            try:
                result = calculate_temperature(
                    pressure_pa=pressure,
                    volume_m3=volume,
                    amount_mol=amount,
                )
                log_calculation("Ideal Gas (T)", f"T = {result:.6g} K")
                r1, r2 = st.columns(2)
                with r1:
                    st.metric("Absolute Temperature (K)", f"{result:.8g} K")
                with r2:
                    st.metric("Celsius Scale (°C)", f"{result - 273.15:.6g} °C")
            except (IdealGasError, TypeError, ValueError) as exc:
                st.error(f"Calculation error: {exc}")

    elif target == "Amount of substance":
        col1, col2, col3 = st.columns(3)
        with col1:
            pressure = st.number_input(
                "Absolute pressure, P (Pa)",
                min_value=0.0,
                value=101325.0,
                key="amount_pressure",
            )
        with col2:
            volume = st.number_input(
                "Volume, V (m³)",
                min_value=0.0,
                value=0.022414,
                format="%.8g",
                key="amount_volume",
            )
        with col3:
            temperature = st.number_input(
                "Temperature, T (K)",
                min_value=0.0,
                value=273.15,
                key="amount_temperature",
            )

        if st.button(
            "Calculate Molar Amount",
            type="primary",
            key="calculate_amount_button",
            use_container_width=True,
        ):
            try:
                result = calculate_amount(
                    pressure_pa=pressure,
                    volume_m3=volume,
                    temperature_k=temperature,
                )
                log_calculation("Ideal Gas (n)", f"n = {result:.6g} mol")
                r1, r2 = st.columns(2)
                with r1:
                    st.metric("Amount of Substance (mol)", f"{result:.8g} mol")
                with r2:
                    st.metric("Molecule Count (×10²³)", f"{result * 6.02214076:.6g}")
            except (IdealGasError, TypeError, ValueError) as exc:
                st.error(f"Calculation error: {exc}")


# ============================================================
# PAGE 4: VISUALIZER
# ============================================================

elif page == "Visualizer":

    page_header(
        "Module 03 · Thermodynamic Plotter",
        "P–V Isotherm Trajectory Inspector",
        "Interactive pressure-volume isotherm curve generator powered by the Ideal Gas kernel.",
        badge="Active Engine",
    )

    vcol1, vcol2 = st.columns([1, 2.1], gap="large")

    with vcol1:
        render_html(
            """
            <div class="tf-section-bar">
                <span>Isotherm Parameters</span>
                <span class="sub">Inputs</span>
            </div>
            """
        )
        iso_n = st.number_input("Molar Amount, n (mol)", min_value=0.01, value=1.0, step=0.5)
        iso_t = st.slider("Isotherm Temperature, T (K)", min_value=100.0, max_value=2000.0, value=298.15, step=25.0)
        v_min = st.number_input("Min Volume (m³)", min_value=0.001, value=0.01, format="%.4f")
        v_max = st.number_input("Max Volume (m³)", min_value=0.005, value=0.10, format="%.4f")

    with vcol2:
        if v_max <= v_min:
            st.error("Max Volume must be strictly greater than Min Volume.")
        else:
            steps = 50
            dv = (v_max - v_min) / (steps - 1)
            chart_data = []
            for i in range(steps):
                v_curr = v_min + i * dv
                p_kpa = calculate_pressure(iso_n, iso_t, v_curr) / 1000.0
                chart_data.append({"Volume (m³)": round(v_curr, 5), "Pressure (kPa)": p_kpa})

            render_html(
                f"""
                <div class="tf-section-bar">
                    <span>Isotherm Curve P(V) at T = {iso_t} K</span>
                    <span class="sub">n = {iso_n} mol</span>
                </div>
                """
            )
            st.line_chart(chart_data, x="Volume (m³)", y="Pressure (kPa)", color="#ffffff")


# ============================================================
# PAGE 5: DOCUMENTATION
# ============================================================

elif page == "Documentation":

    page_header(
        "System Reference",
        "Architecture & Specifications",
        "Reference documentation, model assumptions, and verification guidelines.",
        badge="v0.3 Docs",
    )

    d1, d2 = st.columns(2, gap="medium")

    with d1:
        render_html(
            """
            <div class="tf-card">
                <div class="tf-card-head">
                    <span class="tf-card-tag">Overview</span>
                </div>
                <h3>Purpose & Scope</h3>
                <p>
                    ThermoForge is a deterministic calculation workbench designed for
                    engineering thermodynamics, dimensional analysis, and metallurgical
                    process modeling.
                </p>
            </div>
            <div class="tf-card">
                <div class="tf-card-head">
                    <span class="tf-card-tag">Assumptions</span>
                </div>
                <h3>Ideal Gas & Dimensional Kernels</h3>
                <p>
                    The Ideal Gas module assumes compressibility factor Z = 1.0. For high-pressure
                    or cryogenic regimes, real-gas equations of state should be used.
                </p>
            </div>
            """
        )

    with d2:
        render_html(
            """
            <div class="tf-card">
                <div class="tf-card-head">
                    <span class="tf-card-tag">Inventory</span>
                </div>
                <h3>Installed Calculation Modules</h3>
                <p>
                    • <strong>Unit Converter:</strong> Enforces dimensional homogeneity across
                    7 fundamental physical classes with full-spectrum table readout.<br><br>
                    • <strong>Ideal Gas Solver:</strong> Solves PV = nRT with built-in
                    STP, NTP, SATP, and furnace zone reference presets.<br><br>
                    • <strong>P–V Visualizer:</strong> Generates real-time isothermal
                    compression and expansion curves.
                </p>
            </div>
            """
        )


# ============================================================
# FOOTER
# ============================================================

render_html(
    """
    <div class="tf-footer">
        <span>ThermoForge v0.3</span>
        <span>Engineering Thermodynamics & Scientific Computing</span>
        <span>Verify critical outputs against NIST / JANAF standards.</span>
    </div>
    """
)
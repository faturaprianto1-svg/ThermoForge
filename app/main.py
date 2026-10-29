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

from thermoforge.calculators.sensible_heat import (
    SensibleHeatError,
    calculate_sensible_heat,
)

from thermoforge.simulation.thermal_profile import generate_thermal_profile
from thermoforge.simulation.thermal_visualization import create_thermal_cycle_figure
from thermoforge.simulation.heat_transfer import simulate_lumped_heat_transfer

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

# DESIGN SYSTEM: FUTURISTIC SCIENTIFIC WORKSTATION

render_html(
    """
    <style>
        :root {
            --tf-bg: #070B16;
            --tf-sidebar: #090F1F;
            --tf-panel: #0D1425;
            --tf-panel-alt: #111C32;
            --tf-border: #243653;
            --tf-border-hover: #00E5FF;
            --tf-text: #E8F2FF;
            --tf-muted: #91A4C2;
            --tf-cyan: #00E5FF;
            --tf-violet: #8B5CF6;
            --tf-amber: #FFB020;
            --tf-green: #34D399;
            --tf-font: "Inter", "Segoe UI", Arial, sans-serif;
        }

        html, body, .stApp,
        [data-testid="stMarkdownContainer"],
        [data-testid="stWidgetLabel"],
        [data-testid="stCaptionContainer"],
        div[data-baseweb="select"] span,
        div[data-baseweb="input"] input,
        .stButton > button,
        h1, h2, h3, h4 {
            font-family: var(--tf-font) !important;
        }

        .stApp {
            background:
                radial-gradient(
                    ellipse at 75% 0%,
                    rgba(0, 229, 255, 0.075),
                    transparent 38%
                ),
                radial-gradient(
                    ellipse at 0% 35%,
                    rgba(139, 92, 246, 0.055),
                    transparent 32%
                ),
                var(--tf-bg);
            color: var(--tf-text);
        }

        [data-testid="stAppViewContainer"] {
            background: transparent;
        }

        .block-container {
            max-width: 1480px;
            padding-top: 2rem !important;
            padding-bottom: 3.5rem !important;
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(
                180deg, #0A1020 0%, #080D19 100%
            );
            border-right: 1px solid var(--tf-border);
        }

        [data-testid="stSidebar"] > div:first-child {
            background: transparent;
        }

        [data-testid="stSidebar"] .stRadio
        > div[role="radiogroup"] {
            gap: 0.35rem;
        }

        [data-testid="stSidebar"] .stRadio
        > div[role="radiogroup"] > label {
            padding: 0.65rem 0.8rem;
            border: 1px solid transparent;
            border-radius: 9px;
            transition: all 160ms ease;
        }

        [data-testid="stSidebar"] .stRadio
        > div[role="radiogroup"] > label:hover {
            background: rgba(0, 229, 255, 0.07);
            border-color: rgba(0, 229, 255, 0.25);
        }

        [data-testid="stSidebar"] .stRadio
        > div[role="radiogroup"] > label:has(
            input:checked
        ) {
            background: linear-gradient(
                100deg,
                rgba(0, 229, 255, 0.13),
                rgba(139, 92, 246, 0.09)
            );
            border-color: rgba(0, 229, 255, 0.55);
            box-shadow: inset 3px 0 0 var(--tf-cyan);
        }

        .tf-brand-box {
            padding: 1.15rem 1rem;
            margin-bottom: 1.4rem;
            border: 1px solid rgba(0, 229, 255, 0.35);
            border-radius: 12px;
            background: linear-gradient(
                135deg,
                rgba(0, 229, 255, 0.09),
                rgba(139, 92, 246, 0.09)
            );
            box-shadow: 0 0 24px rgba(0, 229, 255, 0.05);
        }

        .tf-brand-title {
            color: var(--tf-cyan);
            font-size: 1.65rem;
            font-weight: 800;
            letter-spacing: 0.06em;
            text-shadow: 0 0 18px rgba(0, 229, 255, 0.28);
        }

        .tf-brand-sub {
            margin-top: 0.3rem;
            color: var(--tf-muted);
            font-size: 0.7rem;
            letter-spacing: 0.11em;
            text-transform: uppercase;
        }

        .tf-topbar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.8rem 1.5rem;
            padding: 0.75rem 1rem;
            margin-bottom: 2rem;
            background: rgba(13, 20, 37, 0.78);
            border: 1px solid var(--tf-border);
            border-radius: 10px;
            color: var(--tf-muted);
            font-size: 0.76rem;
        }

        .tf-topbar-group {
            display: flex;
            flex-wrap: wrap;
            gap: 0.7rem 1.2rem;
        }

        .tf-topbar-item {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
        }

        .tf-topbar-item strong,
        .tf-topbar-val {
            color: var(--tf-text);
        }

        .tf-dot {
            display: inline-block;
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: var(--tf-green);
            box-shadow: 0 0 10px rgba(52, 211, 153, 0.75);
        }

        .tf-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 1.5rem;
            margin: 0 0 2rem;
            padding-bottom: 1.35rem;
            border-bottom: 1px solid var(--tf-border);
        }

        .tf-eyebrow {
            color: var(--tf-cyan);
            font-size: 0.72rem;
            font-weight: 750;
            letter-spacing: 0.16em;
            text-transform: uppercase;
        }

        .tf-title {
            margin: 0.45rem 0 !important;
            color: #F4F8FF !important;
            font-size: clamp(1.9rem, 3.5vw, 2.8rem) !important;
            font-weight: 800 !important;
            letter-spacing: -0.045em;
            line-height: 1.12;
        }

        .tf-subtitle {
            max-width: 760px;
            margin: 0.65rem 0 0;
            color: var(--tf-muted);
            font-size: 0.98rem;
            line-height: 1.65;
        }

        .tf-badge {
            flex-shrink: 0;
            padding: 0.5rem 0.8rem;
            color: var(--tf-cyan);
            background: rgba(0, 229, 255, 0.07);
            border: 1px solid rgba(0, 229, 255, 0.35);
            border-radius: 8px;
            font-size: 0.72rem;
            font-weight: 750;
            letter-spacing: 0.06em;
        }

        .tf-card {
            height: 100%;
            padding: 1.35rem;
            background: linear-gradient(
                145deg,
                rgba(17, 28, 50, 0.94),
                rgba(11, 18, 34, 0.94)
            );
            border: 1px solid var(--tf-border);
            border-radius: 14px;
            transition:
                border-color 180ms ease,
                transform 180ms ease,
                box-shadow 180ms ease;
        }

        .tf-card:hover {
            border-color: rgba(0, 229, 255, 0.65);
            transform: translateY(-2px);
            box-shadow: 0 8px 30px rgba(0, 229, 255, 0.055);
        }

        .tf-card-head {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 0.8rem;
            margin-bottom: 1rem;
        }

        .tf-card-tag {
            color: var(--tf-cyan);
            font-size: 0.7rem;
            font-weight: 800;
            letter-spacing: 0.12em;
            text-transform: uppercase;
        }

        .tf-card h3 {
            color: #F4F8FF;
            font-size: 1.18rem;
            font-weight: 750;
            margin: 0.6rem 0;
        }

        .tf-card p {
            color: var(--tf-muted);
            font-size: 0.9rem;
            line-height: 1.7;
        }

        .tf-card-meta {
            display: flex;
            flex-wrap: wrap;
            gap: 1.4rem;
            margin-top: 1.4rem;
            padding-top: 1rem;
            border-top: 1px solid var(--tf-border);
            color: var(--tf-muted);
            font-size: 0.76rem;
        }

        .tf-card-meta strong {
            display: block;
            margin-top: 0.35rem;
            color: var(--tf-text);
            font-size: 0.9rem;
        }

        .tf-section-bar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.5rem 1rem;
            margin: 1.1rem 0 1rem;
            padding: 0.8rem 1rem;
            background: rgba(13, 20, 37, 0.85);
            border: 1px solid var(--tf-border);
            border-left: 3px solid var(--tf-cyan);
            border-radius: 8px;
            color: var(--tf-text);
            font-size: 0.84rem;
            font-weight: 750;
            letter-spacing: 0.025em;
        }

        .tf-section-bar .sub {
            color: var(--tf-muted);
            font-size: 0.68rem;
            font-weight: 600;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }

        .tf-table {
            width: 100%;
            border-collapse: separate;
            border-spacing: 0;
            overflow: hidden;
            border: 1px solid var(--tf-border);
            border-radius: 10px;
            font-size: 0.83rem;
        }

        .tf-table th {
            padding: 0.85rem;
            color: var(--tf-cyan);
            background: #111C32;
            text-align: left;
            font-size: 0.7rem;
            letter-spacing: 0.07em;
            text-transform: uppercase;
        }

        .tf-table td {
            padding: 0.8rem 0.85rem;
            color: var(--tf-text);
            border-top: 1px solid rgba(36, 54, 83, 0.65);
            overflow-wrap: anywhere;
        }

        .tf-table tr:nth-child(even) td {
            background: rgba(17, 28, 50, 0.48);
        }

        .tf-table tr.active td {
            background: rgba(0, 229, 255, 0.09);
            color: #FFFFFF;
        }

        .tf-hist-item {
            padding: 0.75rem;
            margin-bottom: 0.55rem;
            background: rgba(13, 20, 37, 0.8);
            border: 1px solid var(--tf-border);
            border-radius: 8px;
        }

        .tf-hist-top {
            display: flex;
            justify-content: space-between;
            gap: 0.5rem;
            color: var(--tf-muted);
            font-size: 0.7rem;
        }

        .tf-hist-val {
            margin-top: 0.45rem;
            color: var(--tf-cyan);
            font-size: 0.8rem;
            overflow-wrap: anywhere;
        }

        [data-testid="stMetric"] {
            padding: 1rem 1.1rem;
            background: linear-gradient(
                145deg,
                rgba(17, 28, 50, 0.92),
                rgba(10, 16, 31, 0.92)
            );
            border: 1px solid var(--tf-border);
            border-radius: 12px;
        }

        [data-testid="stMetricLabel"] {
            color: var(--tf-muted) !important;
            font-size: 0.78rem !important;
        }

        [data-testid="stMetricValue"] {
            color: var(--tf-cyan) !important;
            font-size: clamp(1.2rem, 2vw, 1.8rem) !important;
            font-weight: 800 !important;
            overflow-wrap: anywhere;
        }

        [data-testid="stMetricDelta"] {
            font-size: 0.75rem !important;
        }

        [data-testid="stWidgetLabel"] p {
            color: #C6D5EA !important;
            font-size: 0.84rem !important;
            font-weight: 600;
        }

        input, textarea,
        div[data-baseweb="select"] > div {
            background-color: #0B1324 !important;
            color: var(--tf-text) !important;
            border-color: #304463 !important;
            border-radius: 8px !important;
        }

        input:focus, textarea:focus {
            border-color: var(--tf-cyan) !important;
            box-shadow: 0 0 0 1px var(--tf-cyan) !important;
        }

        .stSlider [data-baseweb="slider"] div[role="slider"] {
            background: var(--tf-cyan) !important;
            border-color: var(--tf-cyan) !important;
            box-shadow: 0 0 12px rgba(0, 229, 255, 0.45);
        }

        .stButton > button {
            min-height: 2.65rem;
            color: var(--tf-text) !important;
            background: #111C32;
            border: 1px solid #304463;
            border-radius: 9px;
            font-weight: 700;
            transition: all 160ms ease;
        }

        .stButton > button:hover {
            color: var(--tf-cyan) !important;
            border-color: var(--tf-cyan);
            background: rgba(0, 229, 255, 0.07);
            box-shadow: 0 0 18px rgba(0, 229, 255, 0.08);
        }

        .stButton > button[kind="primary"] {
            color: #06111C !important;
            background: linear-gradient(
                100deg, #00E5FF, #67F4FF
            ) !important;
            border: 1px solid var(--tf-cyan) !important;
            box-shadow: 0 0 18px rgba(0, 229, 255, 0.14);
        }

        .stButton > button[kind="primary"] p,
        .stButton > button[kind="primary"] span {
            color: #06111C !important;
            -webkit-text-fill-color: #06111C !important;
        }

        .stButton > button[kind="primary"]:hover {
            background: #8BF7FF !important;
            box-shadow: 0 0 24px rgba(0, 229, 255, 0.25);
        }

        [data-testid="stAlert"] {
            border-radius: 10px;
        }

        [data-testid="stExpander"] {
            background: rgba(13, 20, 37, 0.65);
            border: 1px solid var(--tf-border);
            border-radius: 10px;
        }

        .tf-footer {
            display: flex;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 0.8rem 1rem;
            margin-top: 3rem;
            padding-top: 1.2rem;
            border-top: 1px solid var(--tf-border);
            color: var(--tf-muted);
            font-size: 0.78rem;
        }

        [data-testid="stPlotlyChart"] {
            padding: 0.45rem;
            background: rgba(13, 20, 37, 0.75);
            border: 1px solid var(--tf-border);
            border-radius: 12px;
        }

        hr {
            border-color: var(--tf-border) !important;
        }

        @media (max-width: 768px) {
            .block-container {
                padding-top: 1rem !important;
            }

            .tf-header {
                flex-direction: column;
            }

            .tf-title {
                font-size: 1.9rem !important;
            }

            .tf-topbar {
                align-items: flex-start;
            }
        }
    
        /* Typography: Inter + IBM Plex Sans */
        @import url(
            'https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=Inter:wght@400;500;600;700;800&display=swap'
        );

        .tf-title,
        .tf-card h3,
        .tf-section-bar,
        .tf-brand-title,
        h1, h2, h3, h4,
        [data-testid="stMarkdownContainer"] h1,
        [data-testid="stMarkdownContainer"] h2,
        [data-testid="stMarkdownContainer"] h3 {
            font-family: "IBM Plex Sans", "Inter", sans-serif !important;
        }

        html, body, .stApp,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li,
        [data-testid="stWidgetLabel"],
        [data-testid="stCaptionContainer"],
        input, textarea,
        div[data-baseweb="select"] span,
        .stButton > button {
            font-family: "Inter", "IBM Plex Sans", sans-serif !important;
        }

        /* Streamlit header: reveal toolbar on interaction */
        header[data-testid="stHeader"] {
            background: transparent !important;
        }

        [data-testid="stToolbar"] {
            opacity: 0 !important;
            transition: opacity 180ms ease !important;
        }

        header[data-testid="stHeader"]:hover [data-testid="stToolbar"],
        header[data-testid="stHeader"]:focus-within [data-testid="stToolbar"] {
            opacity: 1 !important;
        }

        /* Deploy button: hidden until the header is hovered */
        [data-testid="stDeployButton"] {
            opacity: 0 !important;
            transition: opacity 180ms ease !important;
        }

        header[data-testid="stHeader"]:hover [data-testid="stDeployButton"],
        header[data-testid="stHeader"]:focus-within [data-testid="stDeployButton"] {
            opacity: 1 !important;
        }

    
        /* Montserrat typography */
        @import url(
            'https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&display=swap'
        );

        :root {
            --tf-font: "Montserrat", sans-serif;
        }

        html, body, .stApp,
        [data-testid="stMarkdownContainer"],
        [data-testid="stWidgetLabel"],
        [data-testid="stCaptionContainer"],
        div[data-baseweb="select"] span,
        div[data-baseweb="input"] input,
        input, textarea,
        .stButton > button,
        h1, h2, h3, h4,
        .tf-title, .tf-card h3,
        .tf-section-bar, .tf-brand-title {
            font-family: "Montserrat", sans-serif !important;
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
            "Sensible Heat",
            "Simulation Lab",
            "Visualizer",
            "Documentation",
        ],
        format_func=lambda x: {
            "Overview": "Overview",
            "Unit Converter": "Unit Converter",
            "Ideal Gas Law": "Ideal Gas Solver",
            "Sensible Heat": "Sensible Heat Calculator",
            "Simulation Lab": "Thermal Simulation Lab",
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
# PAGE 4: SENSIBLE HEAT
# ============================================================

elif page == "Sensible Heat":

    page_header(
        "Module 03 · Thermal Energy",
        "Sensible Heat Calculator",
        "Estimate enthalpy change for a material with constant specific heat and no phase change.",
        badge="ΔH = mcₚΔT",
    )

    st.latex(r"\Delta H = m c_p (T_2 - T_1)")

    heat_col1, heat_col2 = st.columns([1, 1], gap="large")

    with heat_col1:
        render_html(
            """
            <div class="tf-section-bar">
                <span>Material Parameters</span>
                <span class="sub">SI Inputs</span>
            </div>
            """
        )

        mass_kg = st.number_input(
            "Mass, m (kg)",
            min_value=0.0,
            value=1.0,
            step=0.1,
            key="sensible_mass_kg",
        )
        specific_heat = st.number_input(
            "Specific Heat Capacity, cp (J/(kg·K))",
            min_value=0.0,
            value=500.0,
            step=10.0,
            key="sensible_cp",
        )
        initial_temp = st.number_input(
            "Initial Temperature, T₁ (K)",
            min_value=0.0,
            value=298.15,
            step=10.0,
            key="sensible_initial_temp_k",
        )
        final_temp = st.number_input(
            "Final Temperature, T₂ (K)",
            min_value=0.0,
            value=500.0,
            step=10.0,
            key="sensible_final_temp_k",
        )
        calculate_sensible = st.button(
            "Calculate Enthalpy Change",
            type="primary",
            use_container_width=True,
            key="calculate_sensible_heat_button",
        )

    with heat_col2:
        render_html(
            """
            <div class="tf-section-bar">
                <span>Model Definition</span>
                <span class="sub">TF-M02</span>
            </div>
            """
        )
        st.markdown("**Governing equation**")
        st.latex(r"\Delta H = m c_p \Delta T")
        st.markdown(
            """
            **Model assumptions**
            - Specific heat capacity is constant over the temperature interval.
            - The material remains in the same phase.
            - Temperatures are entered in kelvin (K).
            - Mass is in kilograms (kg), and specific heat is in J/(kg·K).

            A positive result means the material's enthalpy increases. A negative result
            means its enthalpy decreases.
            """
        )
        st.info(
            "Enthalpy change is not automatically equal to heat transferred. "
            "A full energy balance may be needed to determine heat transfer."
        )

    if calculate_sensible:
        try:
            result = calculate_sensible_heat(
                mass_kg=mass_kg,
                specific_heat_j_kg_k=specific_heat,
                initial_temperature_k=initial_temp,
                final_temperature_k=final_temp,
            )
            log_calculation("Sensible Heat", f"ΔH = {result:.6g} J")

            st.markdown("### Calculation Result")
            result_col1, result_col2 = st.columns(2, gap="medium")
            with result_col1:
                st.metric("Enthalpy Change", f"{result:.8g} J")
            with result_col2:
                st.metric("Enthalpy Change", f"{result / 1000:.8g} kJ")

            if result > 0:
                st.success("The material's enthalpy increased over the specified temperature interval.")
            elif result < 0:
                st.info("The material's enthalpy decreased over the specified temperature interval.")
            else:
                st.info("There is no sensible enthalpy change because the initial and final temperatures are equal.")

            st.caption(
                "Model TF-M02 assumes constant specific heat capacity and no phase change. "
                "For temperature-dependent properties or phase changes, use a more detailed model."
            )
        except (SensibleHeatError, TypeError, ValueError) as exc:
            st.error(f"Calculation error: {exc}")


# ============================================================
# PAGE 5: VISUALIZER
# ============================================================

elif page == "Simulation Lab":

    page_header(
        "Module 04 · Thermal Processing",
        "Thermal Simulation Lab",
        "Explore programmed thermal cycles and transient heat transfer.",
        badge="THERMAL WORKSTATION",
    )

    mode = st.radio(
        "Simulation mode",
        [
            "Programmed Thermal Cycle",
            "Transient Heat Transfer",
        ],
        horizontal=True,
        key="thermal_simulation_mode",
    )

    if mode == "Programmed Thermal Cycle":

        st.markdown(
            "Configure the thermal program, then inspect its "
            "idealized temperature-time profile."
        )

        control_col, result_col = st.columns([1, 2], gap="large")

        with control_col:
            render_html(
                """
                <div class="tf-section-bar">
                    <span>Furnace Parameters</span>
                    <span class="sub">INPUT</span>
                </div>
                """
            )

            initial_temp = st.number_input(
                "Initial temperature (°C)",
                min_value=0.0,
                max_value=2000.0,
                value=25.0,
                step=5.0,
                key="sim_initial_temp",
            )

            target_temp = st.number_input(
                "Target temperature (°C)",
                min_value=0.0,
                max_value=2000.0,
                value=800.0,
                step=25.0,
                key="sim_target_temp",
            )

            heating_rate = st.number_input(
                "Heating rate (°C/min)",
                min_value=0.1,
                max_value=100.0,
                value=10.0,
                step=0.5,
                key="sim_heating_rate",
            )

            holding_time = st.number_input(
                "Holding time (min)",
                min_value=0.0,
                max_value=1000.0,
                value=30.0,
                step=5.0,
                key="sim_holding_time",
            )

            cooling_rate = st.number_input(
                "Cooling rate (°C/min)",
                min_value=0.1,
                max_value=100.0,
                value=5.0,
                step=0.5,
                key="sim_cooling_rate",
            )

            time_step = st.select_slider(
                "Plot resolution (min)",
                options=[0.25, 0.5, 1.0, 2.0, 5.0],
                value=1.0,
                key="sim_time_step",
            )

        try:
            profile = generate_thermal_profile(
                initial_temperature_c=initial_temp,
                target_temperature_c=target_temp,
                heating_rate_c_per_min=heating_rate,
                holding_time_min=holding_time,
                cooling_rate_c_per_min=cooling_rate,
                time_step_min=time_step,
            )

            with result_col:
                render_html(
                    """
                    <div class="tf-section-bar">
                        <span>Thermal Cycle Monitor</span>
                        <span class="sub">MODEL OUTPUT</span>
                    </div>
                    """
                )

                metric1, metric2 = st.columns(2)
                metric1.metric(
                    "Heating",
                    f"{profile.heating_duration_min:.1f} min",
                )
                metric2.metric(
                    "Holding",
                    f"{profile.holding_duration_min:.1f} min",
                )

                metric3, metric4 = st.columns(2)
                metric3.metric(
                    "Cooling",
                    f"{profile.cooling_duration_min:.1f} min",
                )
                metric4.metric(
                    "Total cycle",
                    f"{profile.total_duration_min:.1f} min",
                )

                figure = create_thermal_cycle_figure(
                    profile,
                    target_temperature_c=target_temp,
                )

                st.plotly_chart(
                    figure,
                    use_container_width=True,
                    key="thermal_cycle_chart",
                )

                st.caption(
                    f"{len(profile.time_min)} data points · "
                    f"Initial: {initial_temp:.1f} °C · "
                    f"Target: {target_temp:.1f} °C"
                )

            st.info(
                "MODEL VALIDATION NOTICE\n\n"
                "Idealized thermal profile. Real furnace behavior may differ."
            )

            with st.expander("View model assumptions and limitations"):
                st.markdown(
                    """
                    **Model assumptions**

                    - Heating and cooling rates are constant.
                    - The material is assumed to track the programmed
                      temperature instantly.

                    **Current limitations**

                    - Furnace thermal inertia is not modeled.
                    - Heat loss to the surroundings is not included.
                    - Temperature gradients within the material are not modeled.
                    - Phase transformations and reaction kinetics are excluded.

                    **Engineering note**

                    Use this simulation for thermal process-profile exploration.
                    It is not a validated prediction of real furnace behavior.
                    """
                )

        except ValueError as exc:
            st.error(f"Invalid simulation parameters: {exc}")

    else:

        st.markdown(
            "Calculate the transient temperature response of an object "
            "exchanging heat with a constant-temperature environment."
        )

        input_col, output_col = st.columns([1, 2], gap="large")

        with input_col:
            render_html(
                """
                <div class="tf-section-bar">
                    <span>Heat Transfer Parameters</span>
                    <span class="sub">INPUT</span>
                </div>
                """
            )

            initial_temp_ht = st.number_input(
                "Initial object temperature (°C)",
                min_value=-273.15,
                max_value=3000.0,
                value=25.0,
                step=5.0,
                key="ht_initial_temp",
            )

            ambient_temp_ht = st.number_input(
                "Ambient temperature (°C)",
                min_value=-273.15,
                max_value=3000.0,
                value=200.0,
                step=5.0,
                key="ht_ambient_temp",
            )

            mass_ht = st.number_input(
                "Object mass (kg)",
                min_value=0.001,
                max_value=10000.0,
                value=1.0,
                step=0.1,
                key="ht_mass",
            )

            specific_heat_ht = st.number_input(
                "Specific heat capacity (J/kg·K)",
                min_value=1.0,
                max_value=10000.0,
                value=500.0,
                step=25.0,
                key="ht_specific_heat",
            )

            coefficient_ht = st.number_input(
                "Convection coefficient (W/m²·K)",
                min_value=0.1,
                max_value=10000.0,
                value=25.0,
                step=1.0,
                key="ht_coefficient",
            )

            area_ht = st.number_input(
                "Exposed surface area (m²)",
                min_value=0.0001,
                max_value=10000.0,
                value=0.1,
                step=0.01,
                format="%.4f",
                key="ht_area",
            )

            duration_ht = st.number_input(
                "Simulation duration (s)",
                min_value=0.0,
                max_value=1000000.0,
                value=600.0,
                step=60.0,
                key="ht_duration",
            )

            step_ht = st.number_input(
                "Time step (s)",
                min_value=0.01,
                max_value=10000.0,
                value=1.0,
                step=1.0,
                key="ht_time_step",
            )

        try:
            result = simulate_lumped_heat_transfer(
                initial_temperature_c=initial_temp_ht,
                ambient_temperature_c=ambient_temp_ht,
                mass_kg=mass_ht,
                specific_heat_j_per_kg_k=specific_heat_ht,
                heat_transfer_coefficient_w_per_m2_k=coefficient_ht,
                surface_area_m2=area_ht,
                duration_s=duration_ht,
                time_step_s=step_ht,
            )

            with output_col:
                render_html(
                    """
                    <div class="tf-section-bar">
                        <span>Transient Response Monitor</span>
                        <span class="sub">MODEL OUTPUT</span>
                    </div>
                    """
                )

                metric1, metric2 = st.columns(2)
                metric1.metric(
                    "Time constant",
                    f"{result.time_constant_s:.2f} s",
                )
                metric2.metric(
                    "Final temperature",
                    f"{result.temperature_c[-1]:.2f} °C",
                )

                metric3, metric4 = st.columns(2)
                metric3.metric(
                    "Initial temperature",
                    f"{result.temperature_c[0]:.2f} °C",
                )
                metric4.metric(
                    "Ambient temperature",
                    f"{result.ambient_temperature_c:.2f} °C",
                )

                import plotly.graph_objects as go

                figure = go.Figure()
                figure.add_trace(
                    go.Scatter(
                        x=result.time_s,
                        y=result.temperature_c,
                        mode="lines",
                        name="Object temperature",
                        line=dict(color="#00E5FF", width=3),
                        hovertemplate=(
                            "Time: %{x:.2f} s<br>"
                            "Temperature: %{y:.2f} °C"
                            "<extra></extra>"
                        ),
                    )
                )

                figure.add_hline(
                    y=result.ambient_temperature_c,
                    line_dash="dash",
                    line_color="#FFB020",
                    annotation_text="Ambient temperature",
                )

                figure.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="#070B16",
                    plot_bgcolor="#0D1425",
                    font=dict(
                        family="Montserrat, sans-serif",
                        color="#EAF7FF",
                    ),
                    xaxis_title="Time (s)",
                    yaxis_title="Temperature (°C)",
                    margin=dict(l=20, r=20, t=40, b=20),
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.02,
                        xanchor="left",
                        x=0,
                    ),
                )

                st.plotly_chart(
                    figure,
                    use_container_width=True,
                    key="transient_heat_transfer_chart",
                )

                st.caption(
                    f"{len(result.time_s)} data points · "
                    f"Duration: {result.duration_s:.1f} s"
                )

            st.info(
                "LUMPED-CAPACITANCE MODEL · This model assumes uniform "
                "object temperature, constant material properties, "
                "constant ambient temperature, and convection-only heat "
                "transfer. Radiation, internal temperature gradients, "
                "and phase transformations are not included."
            )

            with st.expander("View governing equation and assumptions"):
                st.latex(
                    r"T(t)=T_\infty+(T_0-T_\infty)e^{-t/\tau}"
                )
                st.latex(r"\tau=\frac{mc_p}{hA}")
                st.markdown(
                    """
                    The model uses the analytical solution for a
                    thermally uniform object exchanging heat with a
                    constant-temperature environment.

                    **Validity:** the lumped-capacitance approximation
                    is most appropriate when the Biot number is small,
                    commonly Bi < 0.1. The Biot number cannot be assessed
                    here without a characteristic length and thermal
                    conductivity.

                    This is an educational engineering model, not a
                    validated prediction for a particular furnace or
                    industrial component.
                    """
                )

        except ValueError as exc:
            st.error(f"Invalid heat-transfer parameters: {exc}")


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
# PAGE 6: DOCUMENTATION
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
                <h3>Ideal Gas & Sensible Heat Models</h3>
                <p>
                    The Ideal Gas module assumes compressibility factor Z = 1.0. For high-pressure
                    or cryogenic regimes, real-gas equations of state should be used. The Sensible
                    Heat model assumes constant specific heat capacity and no phase change.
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
                    • <strong>Sensible Heat Calculator:</strong> Estimates enthalpy change
                    using constant specific heat capacity, assuming no phase change.<br><br>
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
        <span>ThermoForge v0.4</span>
        <span>Engineering Thermodynamics & Scientific Computing</span>
        <span>Verify critical outputs against NIST / JANAF standards.</span>
    </div>
    """
)

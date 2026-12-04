import base64
from datetime import datetime
from html import escape
import math
from pathlib import Path
import sys

_PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import plotly.graph_objects as go
import streamlit as st
from app.visualizations.blast_furnace_3d import render_blast_furnace_3d
from app.studios.blast_furnace_research_page import render_blast_furnace_research_page
from app.studios.blast_furnace_studio_page import render_blast_furnace_studio_page
from app.studios.founder_page import render_founder_page
from app.studios.pv_visualizer_page import render_pv_visualizer_page
from app.studios.solution_steps import frac, render_solution_steps, ufrac
from app.ui.auth_page import render_auth_gate
from app.ui.theme import (
    NAV_MOBILE_LABELS,
    NAV_ROUTE_KEYS,
    THERMOFORGE_WORKSTATION_CSS,
    apply_editorial_plotly_layout,
    get_active_palette,
    get_workstation_css,
)
from thermoforge.auth import AuthUser, build_auth_service
from thermoforge.calculators.pv_processes import REAL_GASES
from thermoforge.thermodynamics import get_default_database

from thermoforge.core.units import (
    UNITS,
    UnitConversionError,
    convert,
    convert_temperature_difference,
)

from thermoforge.calculators.ideal_gas import (
    GAS_CONSTANT,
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

from thermoforge.simulation import (
    HeatTransferModel,
    SimulationRegistry,
    ThermalProfileModel,
)
from thermoforge.simulation.models import BlastFurnaceReductionEquilibriumModel
from thermoforge.simulation.thermal_profile import generate_thermal_profile
from thermoforge.simulation.thermal_visualization import create_thermal_cycle_figure
from thermoforge.simulation.heat_transfer import simulate_lumped_heat_transfer
from thermoforge.export.simulation_export import simulation_to_csv
# ============================================================
# PAGE CONFIGURATION & STATE INITIALIZATION
# ============================================================

_PAGE_ICON_PATH = Path(_PROJECT_ROOT) / "assets" / "visuals" / "thermoforge_logo.png"

st.set_page_config(
    page_title="ThermoForge V1 | Engineering Workstation",
    page_icon=str(_PAGE_ICON_PATH) if _PAGE_ICON_PATH.is_file() else ":material/local_fire_department:",
    layout="wide",
    initial_sidebar_state="auto",
)

if "auth_user" not in st.session_state:
    st.session_state["auth_user"] = None
if "calc_history" not in st.session_state:
    st.session_state["calc_history"] = []
if "activity_log" not in st.session_state:
    st.session_state["activity_log"] = []
if "tf_theme_mode" not in st.session_state:
    st.session_state["tf_theme_mode"] = "light"
if "overview_show_all_modules" not in st.session_state:
    st.session_state["overview_show_all_modules"] = False
if "main_navigation" not in st.session_state:
    st.session_state["main_navigation"] = "Overview"
if "igl_last_target" not in st.session_state:
    st.session_state["igl_last_target"] = None
if "sh_calculated" not in st.session_state:
    st.session_state["sh_calculated"] = False

for _k, _v in {
    "pressure_amount": 1.0,
    "pressure_temperature": 273.15,
    "pressure_volume": 0.022414,
    "volume_amount": 1.0,
    "volume_temperature": 273.15,
    "volume_pressure": 101325.0,
    "temperature_pressure": 101325.0,
    "temperature_volume": 0.022414,
    "temperature_amount": 1.0,
    "amount_pressure": 101325.0,
    "amount_volume": 0.022414,
    "amount_temperature": 273.15,
}.items():
    st.session_state.setdefault(_k, _v)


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

NAV_PAGE_LABELS = {
    "Overview": "Overview",
    "Unit Converter": "Unit Converter",
    "Ideal Gas Law": "Ideal Gas Law",
    "Sensible Heat": "Sensible Heat",
    "Simulation Lab": "Simulation Lab",
    "Visualizer": "Engineering Visualizer",
    "Blast Furnace Studio": "Blast Furnace Studio",
    "Blast Furnace 3D": "Blast Furnace 3D",
    "Documentation": "Scientific References",
    "Founder": "Founder",
}


def render_html(html_str: str) -> None:
    """Safely render HTML blocks without triggering Streamlit code-block parsing."""
    cleaned = "\n".join(
        line.strip() for line in html_str.strip().splitlines() if line.strip()
    )
    st.markdown(cleaned, unsafe_allow_html=True)


def navigate_to(target_page: str) -> None:
    """Safe Streamlit callback for page navigation."""
    st.session_state["main_navigation"] = target_page


def set_theme_mode(mode: str) -> None:
    """Switch workstation surface mode between charcoal dark and warm parchment light."""
    if mode in ("dark", "light"):
        st.session_state["tf_theme_mode"] = mode


def _get_safe_secrets():
    try:
        return st.secrets
    except Exception:
        return None


def _handle_authenticated_user(user: AuthUser) -> None:
    """Store authenticated profile in session state and reset session workspace logs."""
    st.session_state["auth_user"] = {
        "user_id": user.user_id,
        "email": user.email,
        "nickname": user.nickname,
        "backend": user.backend,
        "created_at": user.created_at,
    }
    st.session_state["calc_history"] = []
    st.session_state["activity_log"] = []
    st.session_state["main_navigation"] = "Overview"
    st.session_state["_last_tracked_page"] = None


def sign_out_user() -> None:
    """Sign out the current member and return to the Auth Gate."""
    st.session_state["auth_user"] = None
    st.session_state["calc_history"] = []
    st.session_state["activity_log"] = []
    st.session_state["_last_tracked_page"] = None
    st.session_state["main_navigation"] = "Overview"


def render_footer(user_nickname: str | None = None) -> None:
    member_note = (
        f" &nbsp;|&nbsp; Signed in as <span class='tf-footer-strong'>{escape(user_nickname)}</span>"
        if user_nickname
        else ""
    )
    render_html(
        f"""
        <div class="tf-footer">
            <span><span class="tf-footer-strong">ThermoForge</span> V1.0 &nbsp;|&nbsp; Built for Engineers, Designed for Discovery.</span>
            <span><span class="tf-footer-strong">Fatur Humaidy Aprianto</span> &nbsp;|&nbsp; Founder, CEO, CFO &amp; CMO{member_note}</span>
        </div>
        """
    )


def toggle_overview_directory(expand: bool | None = None) -> None:
    """Toggle expanded module and dimensional directory on Overview."""
    current = bool(st.session_state.get("overview_show_all_modules", False))
    st.session_state["overview_show_all_modules"] = (not current) if expand is None else expand


def record_activity(label: str) -> None:
    """Append an authentic timestamped event to session activity timeline."""
    now_dt = datetime.now()
    entries = st.session_state.setdefault("activity_log", [])
    if entries and entries[0].get("label") == label:
        entries[0]["ts"] = now_dt
        return
    entries.insert(0, {"label": label, "ts": now_dt})
    st.session_state["activity_log"] = entries[:8]


def _format_relative_time(ts: datetime) -> str:
    """Format timestamp cleanly into human-readable elapsed time."""
    delta_s = max(0, int((datetime.now() - ts).total_seconds()))
    if delta_s < 45:
        return "Just now"
    if delta_s < 90:
        return "1 minute ago"
    if delta_s < 3600:
        return f"{delta_s // 60} minutes ago"
    return ts.strftime("%H:%M")


@st.cache_data(show_spinner=False)
def _load_visual_asset_uri(filename: str) -> str | None:
    """Load an image asset under assets/visuals/ as a base64 data URI."""
    asset_path = Path(_PROJECT_ROOT) / "assets" / "visuals" / filename
    if not asset_path.is_file():
        return None
    mime_type = {
        ".png": "image/png",
        ".webp": "image/webp",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
    }.get(asset_path.suffix.lower(), "image/jpeg")
    encoded = base64.b64encode(asset_path.read_bytes()).decode("ascii")
    return f"data:{mime_type};base64,{encoded}"


def log_calculation(module_name: str, expression: str) -> None:
    """Store recent calculation telemetry entries in sidebar ledger and activity log."""
    timestamp = datetime.now().strftime("%H:%M")
    st.session_state["calc_history"].insert(
        0, {"time": timestamp, "mod": module_name, "expr": expression}
    )
    st.session_state["calc_history"] = st.session_state["calc_history"][:6]
    record_activity(f"Ran {module_name}")


def apply_gas_preset(p_val: float, v_val: float, t_val: float, n_val: float) -> None:
    """Populate standard reference conditions into Ideal Gas Solver session inputs."""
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


def get_simulation_catalog() -> SimulationRegistry:
    """Build a registry exposing the active deterministic simulation models."""
    registry = SimulationRegistry()
    registry.register(ThermalProfileModel())
    registry.register(HeatTransferModel())
    registry.register(BlastFurnaceReductionEquilibriumModel())
    return registry


# ============================================================
# DESIGN SYSTEM & TOP WORKSTATION HEADER BAR
# ============================================================
active_theme = st.session_state.get("tf_theme_mode", "dark")
render_html(get_workstation_css(active_theme))

with st.container(key="tf_topbar_container"):
    st.markdown('<div class="tf-topbar-sentinel" style="display:none;"></div>', unsafe_allow_html=True)
    tb_left, tb_status, tb_toggle = st.columns([6.6, 1.35, 1.15])
    with tb_left:
        render_html(
            """
            <div class="tf-topbar-title">
                <span class="tf-topbar-brand">ThermoForge</span>
                <span class="tf-topbar-ver">V1.0</span>
                <span class="tf-topbar-div">|</span>
                <span class="tf-topbar-sub">Integrated Engineering Calculation and Simulation Platform</span>
            </div>
            """
        )
    with tb_status:
        render_html(
            f"""
            <div class="tf-topbar-status" title="Standards: BIPM SI / NIST-JANAF SRD 13 | R = {GAS_CONSTANT:.5f} J/(mol*K) | T0 = 273.15 K | P0 = 101,325 Pa">
                <span class="tf-dot"></span>
                <span>Ready</span>
            </div>
            """
        )
    with tb_toggle:
        with st.container(key="tf_theme_pill_container"):
            st.markdown('<div class="tf-pill-wrap" style="display:none;"></div>', unsafe_allow_html=True)
            tcol_light, tcol_dark = st.columns(2)
            with tcol_light:
                st.button(
                    "☀",
                    key="theme_mode_light_btn",
                    type="primary" if active_theme == "light" else "secondary",
                    on_click=set_theme_mode,
                    args=("light",),
                    width="stretch",
                )
            with tcol_dark:
                st.button(
                    "☾",
                    key="theme_mode_dark_btn",
                    type="primary" if active_theme == "dark" else "secondary",
                    on_click=set_theme_mode,
                    args=("dark",),
                    width="stretch",
                )


# ============================================================
# AUTHENTICATION GATE (LOGIN & REGISTRATION)
# ============================================================
_brand_logo_uri = _load_visual_asset_uri("thermoforge_logo.png")

auth_user = st.session_state.get("auth_user")
if not auth_user:
    auth_service = build_auth_service(secrets=_get_safe_secrets())
    render_auth_gate(
        auth_service=auth_service,
        hero_uri=_load_visual_asset_uri("blast_furnace_hero.jpg"),
        logo_uri=_brand_logo_uri,
        on_authenticated=_handle_authenticated_user,
    )
    render_footer()
    st.stop()

_auth_info = auth_user if isinstance(auth_user, dict) else {}
_auth_nickname = str(_auth_info.get("nickname", "Member"))
_auth_email = str(_auth_info.get("email", ""))
_auth_initial = _auth_nickname.strip()[:1].upper() or "U"


# ============================================================
# SIDEBAR: MEMBER PROFILE, NAVIGATION & CALCULATION LEDGER
# ============================================================

with st.sidebar:
    _sidebar_mark_inner = (
        f'<img class="tf-brand-logo-img" src="{_brand_logo_uri}" alt="ThermoForge logo" />'
        if _brand_logo_uri
        else (
            '<svg viewBox="0 0 36 36" width="24" height="24" fill="none">'
            '<rect x="3" y="3" width="30" height="30" rx="4" stroke="#B4835A" stroke-width="1.2" opacity="0.65" />'
            '<path d="M10.5 11.5 H25.5 M10.5 11.5 V14 M25.5 11.5 V14 M18 11.5 V26.5 M14.8 26.5 H21.2" stroke="#C99A70" stroke-width="1.8" stroke-linecap="round" />'
            '</svg>'
        )
    )
    render_html(
        f"""
        <div class="tf-brand-box">
            <div class="tf-brand-row">
                <span class="tf-brand-mark" aria-hidden="true">
                    {_sidebar_mark_inner}
                </span>
                <div>
                    <div class="tf-brand-title">ThermoForge</div>
                    <div class="tf-brand-sub">V1.0</div>
                </div>
            </div>
        </div>
        """
    )

    render_html(
        f"""
        <div class="tf-user-card">
            <span class="tf-user-avatar">{escape(_auth_initial)}</span>
            <div class="tf-user-meta">
                <div class="tf-user-nick" title="{escape(_auth_nickname)}">{escape(_auth_nickname)}</div>
                <div class="tf-user-email" title="{escape(_auth_email)}">{escape(_auth_email)}</div>
            </div>
        </div>
        """
    )
    st.button(
        "Sign Out",
        key="auth_logout_btn",
        on_click=sign_out_user,
        width="stretch",
    )
    st.markdown("<div style='height:0.35rem;'></div>", unsafe_allow_html=True)

    page = st.session_state.get("main_navigation", "Overview")
    with st.container(key="tf_sidebar_nav"):
        for route_name, widget_key in NAV_ROUTE_KEYS:
            st.button(
                NAV_PAGE_LABELS.get(route_name, route_name),
                key=widget_key,
                type="primary" if page == route_name else "secondary",
                on_click=navigate_to,
                args=(route_name,),
                width="stretch",
            )

    if st.session_state.get("_last_tracked_page") != page:
        st.session_state["_last_tracked_page"] = page
        record_activity(f"Opened {NAV_PAGE_LABELS.get(page, page)}")

    st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)

    ledger_count = len(st.session_state["calc_history"])
    with st.expander(f"Calculation Ledger ({ledger_count})", expanded=False):
        if not st.session_state["calc_history"]:
            render_html(
                """
                <div style="font-size: 0.9rem; color: var(--tf-muted); padding: 0.55rem 0.65rem; border: 1px dashed var(--tf-border); border-radius: 5px; font-style: italic;">
                    No calculations logged yet. Run a solver to record results.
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
            if st.button("Clear Ledger", width="stretch", key="clear_tape"):
                st.session_state["calc_history"] = []
                st.rerun()

    render_html(
        """
        <div class="tf-sidebar-crest">
            <svg viewBox="0 0 120 68" width="116" height="64" fill="none" aria-hidden="true">
                <ellipse cx="60" cy="34" rx="44" ry="16" stroke="rgba(180,131,90,0.28)" stroke-width="0.9" transform="rotate(-18 60 34)" />
                <ellipse cx="60" cy="34" rx="44" ry="16" stroke="rgba(180,131,90,0.28)" stroke-width="0.9" transform="rotate(18 60 34)" />
                <ellipse cx="60" cy="34" rx="18" ry="29" stroke="rgba(180,131,90,0.22)" stroke-width="0.85" />
                <circle cx="60" cy="34" r="3.4" fill="rgba(201,154,112,0.58)" />
                <circle cx="24" cy="24" r="1.6" fill="rgba(201,154,112,0.48)" />
                <circle cx="96" cy="44" r="1.6" fill="rgba(201,154,112,0.48)" />
            </svg>
            <div class="tf-sidebar-crest-tag">Engineering<br />Beyond Calculation.</div>
        </div>
        """
    )


# ============================================================
# MOBILE SWIPE QUICK-NAVIGATION BAR
# ============================================================

with st.container(key="tf_mobile_nav_bar", horizontal=True, wrap=False):
    for route_name, widget_key in NAV_ROUTE_KEYS:
        st.button(
            NAV_MOBILE_LABELS.get(route_name, route_name),
            key=f"mob_{widget_key}",
            type="primary" if page == route_name else "secondary",
            on_click=navigate_to,
            args=(route_name,),
        )
    st.button(
        "Sign Out",
        key="mob_auth_logout",
        type="secondary",
        on_click=sign_out_user,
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

    janaf_count = len(get_default_database().list_tables())
    sim_registry = get_simulation_catalog()
    sim_count = len(sim_registry.list_all())
    dim_count = len({u.dimension for u in UNITS.values()})

    etching_uri = _load_visual_asset_uri("blast_furnace_etching.jpg") or _load_visual_asset_uri("blast_furnace_hero.jpg")
    thumb_uri = _load_visual_asset_uri("blast_furnace_thumb.jpg") or etching_uri

    # Reference Editorial Study Hero (Spectral Medium study title + architectural blast furnace cutaway)
    hero_left, hero_right = st.columns([0.95, 1.35], gap="large")
    with hero_left:
        render_html(
            """
            <div class="tf-ref-hero-copy">
                <div class="tf-ref-eyebrow">Last opened study</div>
                <h1 class="tf-ref-study-title">Blast furnace<br/>baseline</h1>
                <div class="tf-ref-study-sub">Blast Furnace Studio</div>
            </div>
            """
        )
        act_c1, act_c2 = st.columns([1.15, 0.9], gap="small")
        with act_c1:
            st.button(
                "Resume study  →",
                key="ov_resume_study_btn",
                type="primary",
                on_click=navigate_to,
                args=("Blast Furnace Studio",),
                width="stretch",
            )
        with act_c2:
            st.button(
                "New study",
                key="ov_new_study_btn",
                on_click=navigate_to,
                args=("Blast Furnace 3D",),
                width="stretch",
            )
    with hero_right:
        if etching_uri:
            render_html(
                f"""
                <div class="tf-ref-etching-wrap">
                    <img src="{etching_uri}" alt="Blast furnace cutaway architectural illustration" class="tf-ref-etching" />
                </div>
                """
            )

    render_html('<div class="tf-ref-divider"></div>')

    # Reference Two-Column Tools Directory (IBM Plex Sans + tabular-nums formulas)
    t_left, t_right = st.columns(2, gap="large")
    with t_left:
        render_html('<h2 class="tf-ref-tool-col-head">Calculation tools</h2>')
        calc_tools = [
            ("Unit Converter", "Pa ↔ kPa", "Unit Converter", "ov_tool_uc"),
            ("Ideal Gas Law", "PV = nRT", "Ideal Gas Law", "ov_tool_igl"),
            ("Sensible Heat", "Q = mcΔT", "Sensible Heat", "ov_tool_sh"),
        ]
        for label, formula, target_pg, btn_key in calc_tools:
            c1, c2, c3 = st.columns([1.4, 1.0, 0.45], gap="small")
            with c1:
                render_html(f'<div class="tf-ref-tool-name">{label}</div>')
            with c2:
                render_html(f'<div class="tf-ref-tool-formula">{formula}</div>')
            with c3:
                st.button("→", key=btn_key, on_click=navigate_to, args=(target_pg,), width="stretch")
            render_html('<div class="tf-ref-row-line"></div>')

    with t_right:
        render_html('<h2 class="tf-ref-tool-col-head">Simulation tools</h2>')
        sim_tools = [
            ("Blast Furnace 3D", "Blast Furnace 3D", "ov_tool_bf3d"),
            ("Simulation Lab", "Simulation Lab", "ov_tool_simlab"),
            ("Engineering Visualizer", "Engineering Visualizer", "ov_tool_engvis"),
        ]
        for label, target_pg, btn_key in sim_tools:
            c1, c2 = st.columns([2.4, 0.45], gap="small")
            with c1:
                render_html(f'<div class="tf-ref-tool-name">{label}</div>')
            with c2:
                st.button("→", key=btn_key, on_click=navigate_to, args=(target_pg,), width="stretch")
            render_html('<div class="tf-ref-row-line"></div>')

    show_dir = bool(st.session_state.get("overview_show_all_modules", False))
    st.button(
        "Hide Modules  ↑" if show_dir else "Explore Modules  →",
        key="hero_explore_modules_btn",
        on_click=toggle_overview_directory,
    )

    # Row 1: Five Restrained Quick-Access Feature Cards
    feature_specs = [
        (
            "Engineering Calculators",
            "Reliable and accurate calculations",
            "Unit Converter",
            "feat_calc",
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"><rect x="4.5" y="2.5" width="15" height="19" rx="2"/><rect x="7.5" y="5.5" width="9" height="4" rx="0.8"/><path d="M8 13h2m2 0h2m-6 3.5h2m2 0h2m4-3.5v3.5"/></svg>',
        ),
        (
            "Simulation Platform",
            "Explore thermal phenomena",
            "Simulation Lab",
            "feat_sim",
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="13" rx="2"/><path d="M6.5 11.5h2.5l2-3.8 2.8 5.2 1.8-2.4H18"/><path d="M8 20h8"/></svg>',
        ),
        (
            "3D Visualization",
            "Interactive engineering models",
            "Blast Furnace Studio",
            "feat_3d",
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2.5 20 7v10l-8 4.5L4 17V7z"/><path d="M12 11.8 20 7"/><path d="M12 11.8v9.7"/><path d="M12 11.8 4 7"/></svg>',
        ),
        (
            "Scientific References",
            "Trusted academic sources",
            "Documentation",
            "feat_docs",
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19V5a2 2 0 0 1 2-2h3v16H6a2 2 0 0 0-2 2z"/><path d="M9 3h5a2 2 0 0 1 2 2v14h-7z"/><path d="M16 7l3.5 11.5-2.5.8L14 9"/></svg>',
        ),
        (
            "Founder",
            "Meet the mind behind ThermoForge",
            "Founder",
            "feat_founder",
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="7.8" r="3.8"/><path d="M5 19.5c0-3.3 3.1-5.5 7-5.5s7 2.2 7 5.5"/></svg>',
        ),
    ]

    with st.container(key="ov_feat_grid"):
        fcols = st.columns(5, gap="small")
        for col, (title_txt, desc_txt, target_pg, key_id, svg_icon) in zip(fcols, feature_specs):
            with col:
                render_html(
                    f"""
                    <div class="tf-feat-card-body">
                        <div class="tf-feat-icon">{svg_icon}</div>
                        <div class="tf-feat-title">{title_txt}</div>
                        <div class="tf-feat-desc">{desc_txt}</div>
                    </div>
                    """
                )
                st.button(
                    "→",
                    key=f"ov_{key_id}",
                    on_click=navigate_to,
                    args=(target_pg,),
                )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    # Row 2: Available Modules | Simulation Status | Recent Activity
    lp1, lp2, lp3 = st.columns([1.12, 1.28, 1.02], gap="medium")

    with lp1:
        st.markdown('<div class="tf-panel-head-sentinel" style="display:none;"></div>', unsafe_allow_html=True)
        render_html(
            """
            <div class="tf-lower-head-left">
                <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#C99A70" stroke-width="1.7"><rect x="3" y="3" width="7" height="7" rx="1.4"/><rect x="14" y="3" width="7" height="7" rx="1.4"/><rect x="3" y="14" width="7" height="7" rx="1.4"/><rect x="14" y="14" width="7" height="7" rx="1.4"/></svg>
                <span>Available Modules</span>
            </div>
            """
        )
        st.markdown('<div class="tf-head-action">', unsafe_allow_html=True)
        st.button(
            "Close Modules ↑" if show_dir else "View All →",
            key="ov_view_all_btn",
            on_click=toggle_overview_directory,
            width="content",
        )
        st.markdown("</div>", unsafe_allow_html=True)

        render_html('<div class="tf-lower-divider"></div>')

        quick_modules = [
            (
                "Unit Converter",
                "Convert engineering units cleanly",
                "Unit Converter",
                "mod_uc",
                '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="7" cy="7" r="3"/><circle cx="17" cy="7" r="3"/><circle cx="7" cy="17" r="3"/><circle cx="17" cy="17" r="3"/></svg>',
            ),
            (
                "Ideal Gas Law",
                "Solve PV = nRT with precision",
                "Ideal Gas Law",
                "mod_igl",
                '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="13" r="7.5"/><path d="M12 13l3-3"/><path d="M9.5 3h5"/></svg>',
            ),
            (
                "Sensible Heat",
                "Calculate heat transfer accurately",
                "Sensible Heat",
                "mod_sh",
                '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M14 14.5V4a2 2 0 0 0-4 0v10.5a4 4 0 1 0 4 0z"/></svg>',
            ),
        ]

        with st.container(key="ov_avail_panel"):
            for m_title, m_sub, m_target, m_key, m_svg in quick_modules:
                rc_info, rc_btn = st.columns([5.0, 1.0], gap="small")
                with rc_info:
                    render_html(
                        f"""
                        <div class="tf-mod-row-item">
                            <span class="tf-mod-row-badge">{m_svg}</span>
                            <div>
                                <div class="tf-mod-row-title">{m_title}</div>
                                <div class="tf-mod-row-sub">{m_sub}</div>
                            </div>
                        </div>
                        """
                    )
                with rc_btn:
                    st.markdown('<div class="tf-mod-row-btn">', unsafe_allow_html=True)
                    st.button(
                        "→",
                        key=f"ov_{m_key}",
                        on_click=navigate_to,
                        args=(m_target,),
                    )
                    st.markdown("</div>", unsafe_allow_html=True)

    with lp2:
        st.markdown('<div class="tf-panel-head-sentinel" style="display:none;"></div>', unsafe_allow_html=True)
        with st.container(key="ov_sim_head"):
            s_left, s_right = st.columns([2.6, 1.4])
            with s_left:
                render_html(
                    """
                    <div class="tf-lower-head-left">
                        <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#C99A70" stroke-width="1.7"><path d="M3 12h4l2.5-6 4 12 2.5-6h5"/></svg>
                        <span>Simulation Status</span>
                    </div>
                    """
                )
            with s_right:
                render_html('<div class="tf-ready-pill"><span class="tf-dot"></span><span>Ready</span></div>')

        render_html('<div class="tf-lower-divider"></div>')

        with st.container(key="ov_sim_body"):
            sc_img, sc_copy = st.columns([0.76, 1.44], gap="small")
            with sc_img:
                if thumb_uri:
                    render_html(
                        f'<img class="tf-sim-thumb" src="{thumb_uri}" alt="Blast Furnace Dusk Model Thumbnail" />'
                    )
            with sc_copy:
                render_html(
                    """
                    <div>
                        <div class="tf-sim-title">Blast Furnace 3D</div>
                        <div class="tf-sim-desc">
                            Explore the structure and operation of a blast furnace.
                        </div>
                    </div>
                    """
                )
                st.markdown('<div class="tf-cta-pill">', unsafe_allow_html=True)
                st.button(
                    "Open Visualization  →",
                    key="ov_open_bf3d_card",
                    width="stretch",
                    on_click=navigate_to,
                    args=("Blast Furnace 3D",),
                )
                st.markdown("</div>", unsafe_allow_html=True)

    with lp3:
        st.markdown('<div class="tf-panel-head-sentinel" style="display:none;"></div>', unsafe_allow_html=True)
        render_html(
            """
            <div class="tf-lower-head-left">
                <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#C99A70" stroke-width="1.7"><circle cx="12" cy="12" r="9"/><path d="M12 7.5V12l3 2"/></svg>
                <span>Recent Activity</span>
            </div>
            """
        )
        st.markdown('<div class="tf-head-action">', unsafe_allow_html=True)
        if st.button("Clear →", key="ov_clear_activity", width="content"):
            st.session_state["activity_log"] = []
            st.session_state["calc_history"] = []
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        render_html('<div class="tf-lower-divider"></div>')

        activities = st.session_state.get("activity_log", [])
        if not activities:
            render_html(
                """
                <div class="tf-timeline">
                    <div class="tf-timeline-item">
                        <span class="tf-timeline-label" style="font-style:italic; color: var(--tf-muted);">Session cleared · Ready for next calculation</span>
                        <span class="tf-timeline-time">Now</span>
                    </div>
                </div>
                """
            )
        else:
            timeline_items = ""
            for entry in activities[:4]:
                rel = _format_relative_time(entry["ts"])
                timeline_items += f"""
                <div class="tf-timeline-item">
                    <span class="tf-timeline-label">{entry["label"]}</span>
                    <span class="tf-timeline-time">{rel}</span>
                </div>
                """
            render_html(f'<div class="tf-timeline">{timeline_items}</div>')

    # Full Module & SI Reference Directory (toggled by Explore Modules / View All)
    if show_dir:
        st.markdown("<div style='height:1.15rem;'></div>", unsafe_allow_html=True)
        render_html(
            f"""
            <div class="tf-section-bar">
                <span>Complete Engineering Directory</span>
                <span class="sub">{len(UNITS)} SI Symbols ({dim_count} Dim.) · {sim_count} Simulation Models · {janaf_count} NIST-JANAF SRD 13 Tables · {len(REAL_GASES)} Real Gases</span>
            </div>
            """
        )

        dcol1, dcol2, dcol3, dcol4 = st.columns(4, gap="medium")
        with dcol1:
            render_html(
                """
                <div class="tf-card">
                    <div>
                        <div class="tf-card-head"><span class="tf-card-tag">Module 04 · Transient</span></div>
                        <h3>Simulation Lab</h3>
                        <p>Programmed heating-holding-cooling cycles and lumped-capacitance convective transients with CSV export.</p>
                    </div>
                    <div class="tf-card-meta"><div>Export<strong>CSV</strong></div><div>Engine<strong>ODE</strong></div></div>
                </div>
                """
            )
            st.button("Open Simulation Lab", key="dir_open_sim_lab", width="stretch", on_click=navigate_to, args=("Simulation Lab",))
        with dcol2:
            render_html(
                """
                <div class="tf-card">
                    <div>
                        <div class="tf-card-head"><span class="tf-card-tag">Module 05 · P-V Work</span></div>
                        <h3>Engineering Visualizer</h3>
                        <p>Boundary work integral, Carnot and Otto closed cycles, and van der Waals EOS real-gas deviation.</p>
                    </div>
                    <div class="tf-card-meta"><div>Cycles<strong>Carnot · Otto</strong></div><div>EOS<strong>Ideal + vdW</strong></div></div>
                </div>
                """
            )
            st.button("Open Engineering Visualizer", key="dir_open_pv", width="stretch", on_click=navigate_to, args=("Visualizer",))
        with dcol3:
            render_html(
                """
                <div class="tf-card">
                    <div>
                        <div class="tf-card-head"><span class="tf-card-tag">Module 06 · Flagship</span></div>
                        <h3>Blast Furnace Studio</h3>
                        <p>12-zone 3D cutaway paired with NIST-JANAF SRD 13 equilibrium workbenches and Baur-Glaessner curves.</p>
                    </div>
                    <div class="tf-card-meta"><div>Thermodata<strong>NIST SRD 13</strong></div><div>Engine<strong>Three.js</strong></div></div>
                </div>
                """
            )
            st.button("Open Blast Furnace Studio", key="dir_open_bfs", width="stretch", on_click=navigate_to, args=("Blast Furnace Studio",))
        with dcol4:
            render_html(
                """
                <div class="tf-card">
                    <div>
                        <div class="tf-card-head"><span class="tf-card-tag">Module 07 · Staged 3D</span></div>
                        <h3>Blast Furnace 3D</h3>
                        <p>Industrial furnace anatomy with bustling pipe details, component explorer, and 8-stage operational flow.</p>
                    </div>
                    <div class="tf-card-meta"><div>Operation<strong>8 Stages</strong></div><div>Cutaway<strong>Interactive</strong></div></div>
                </div>
                """
            )
            st.button("Open Blast Furnace 3D", key="dir_open_bf3d", width="stretch", on_click=navigate_to, args=("Blast Furnace 3D",))

        st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
        dim_rows = ""
        for dim in sorted({u.dimension for u in UNITS.values()}):
            symbols = ", ".join(s for s, u in UNITS.items() if u.dimension == dim)
            dim_code = DIMENSIONAL_SYMBOLS.get(dim, "-")
            dim_rows += f"""
            <tr>
                <td style="font-weight: 600;">{dim.title()}</td>
                <td class="tf-mono">[{dim_code}]</td>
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
                        <th>Available SI &amp; Engineering Units</th>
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
    dim_symbol = DIMENSIONAL_SYMBOLS.get(selected_dimension, "-")

    page_header(
        "Module 01 · Dimensional Scaler",
        "Engineering Unit Converter",
        "Convert physical quantities with strict dimensional homogeneity, affine temperature offsets, and full-spectrum readout.",
        badge=f"Dimension: [{dim_symbol}]",
    )

    left_col, right_col = st.columns([1.08, 1.0], gap="large")

    with left_col:
        render_html(
            """
            <div class="tf-section-bar">
                <span>Conversion Parameters</span>
                <span class="sub">Dimension, Scale &amp; Input</span>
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
        if st.session_state.get("unit_from") not in available_units:
            st.session_state["unit_from"] = available_units[0]
        if st.session_state.get("unit_to") not in available_units:
            st.session_state["unit_to"] = available_units[min(1, len(available_units) - 1)]

        temp_mode = "Absolute Temperature Scale"
        if selected_dimension == "temperature":
            temp_mode = st.radio(
                "Temperature Conversion Mode",
                ["Absolute Temperature Scale", "Temperature Difference (Delta T)"],
                horizontal=True,
                key="unit_temp_mode",
            )

        c1, c2 = st.columns(2)
        with c1:
            from_unit = st.selectbox("From Unit", available_units, key="unit_from")
        with c2:
            to_unit = st.selectbox(
                "To Unit",
                available_units,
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
            width="stretch",
            key="convert_button",
        )

        _delta_unit_map = {
            "K": "delta_K",
            "degC": "delta_degC",
            "degF": "delta_degF",
        }
        _uc_steps_to_render = None
        try:
            is_interval_mode = (
                selected_dimension == "temperature"
                and temp_mode == "Temperature Difference (Delta T)"
            )
            if is_interval_mode:
                live_result = convert_temperature_difference(
                    value,
                    _delta_unit_map[from_unit],
                    _delta_unit_map[to_unit],
                )
                mode_tag = "Delta T"
            else:
                live_result = convert(value, from_unit, to_unit)
                mode_tag = "Absolute" if selected_dimension == "temperature" else "Linear SI"

            if convert_btn:
                prefix = "Delta " if is_interval_mode else ""
                log_calculation(
                    f"Unit ({mode_tag})",
                    f"{prefix}{value:.6g} {from_unit} = {prefix}{live_result:.6g} {to_unit}",
                )
                st.rerun()

            st.markdown('<div class="tf-result-reveal">', unsafe_allow_html=True)
            m1, m2, m3 = st.columns(3)
            with m1:
                st.metric(f"Converted ({to_unit})", f"{live_result:.8g}")
            with m2:
                st.metric("Scientific Notation", f"{live_result:.4e}")
            with m3:
                if is_interval_mode:
                    scale_ratio = convert_temperature_difference(
                        1.0,
                        _delta_unit_map[from_unit],
                        _delta_unit_map[to_unit],
                    )
                    st.metric("Interval Ratio", f"1:{scale_ratio:.4g}")
                elif selected_dimension == "temperature":
                    kelvin_equiv = convert(value, from_unit, "K")
                    st.metric("Absolute Kelvin", f"{kelvin_equiv:.6g} K")
                else:
                    unit_ratio = convert(1.0, from_unit, to_unit)
                    st.metric(f"Scale (1 {from_unit})", f"{unit_ratio:.5g} {to_unit}")
            st.markdown("</div>", unsafe_allow_html=True)

            if selected_dimension == "temperature":
                st.info(
                    "Absolute conversion applies zero-point offsets (for example, 0 °C = 273.15 K). "
                    "Temperature Difference mode (Delta T) applies pure degree scaling only (for example, ΔT = 10 °C = 10 K = 18 °F)."
                )
                if not is_interval_mode and convert(value, from_unit, "K") < 0.0:
                    st.warning("Converted temperature is below absolute zero (0 K): mathematically affine, physically unattainable.")

            # Worked student solution for Unit Converter with stacked equations
            if is_interval_mode:
                _uc_steps_to_render = [
                    {
                        "step": "1",
                        "title": "Verify Temperature Interval Mode (Delta T)",
                        "formula": f"ΔT ({from_unit})  ->  ΔT ({to_unit})   [zero-point offsets cancel]",
                        "detail": "When subtracting two temperatures (T₂ - T₁), additive offsets such as +273.15 K or +32 °F cancel identically.",
                    },
                    {
                        "step": "2",
                        "title": "Apply Pure Degree Scale Ratio",
                        "formula_html": f'<span class="tf-eq-grp">ΔT_out = {value:.6g} × {scale_ratio:.6g} = {live_result:.8g} {to_unit}</span>',
                        "detail_html": f"Since 1 Δ{from_unit} = {scale_ratio:.6g} Δ{to_unit} (ratio = {frac(f'scale({from_unit})', f'scale({to_unit})', small=True)}), multiplying preserves interval homogeneity.",
                    },
                ]
            elif selected_dimension == "temperature":
                k_val = convert(value, from_unit, "K")
                _uc_steps_to_render = [
                    {
                        "step": "1",
                        "title": "Anchor Input to Absolute Kelvin Reference (SI Θ)",
                        "formula": f"T(K) = ({value:.6g} {from_unit} -> Kelvin) = {k_val:.6g} K",
                        "detail": "Absolute temperature scales differ by both degree size and zero-point offset, so converting through Kelvin prevents offset errors.",
                    },
                    {
                        "step": "2",
                        "title": f"Transform Kelvin to Target Unit ({to_unit})",
                        "formula": f"T({to_unit}) = {k_val:.6g} K -> {live_result:.8g} {to_unit}",
                        "detail": f"Final result in {to_unit} is {live_result:.8g} (scientific notation: {live_result:.4e}).",
                    },
                ]
            else:
                f_from = UNITS[from_unit].factor
                f_to = UNITS[to_unit].factor
                si_mid = value * f_from
                _uc_steps_to_render = [
                    {
                        "step": "1",
                        "title": f"Verify Dimensional Homogeneity ([{dim_symbol}])",
                        "formula": f"Dimension: {selected_dimension.title()}  |  {from_unit} -> SI Base -> {to_unit}",
                        "detail": f"Both '{from_unit}' and '{to_unit}' measure {selected_dimension}, so linear conversion is dimensionally valid.",
                    },
                    {
                        "step": "2",
                        "title": "Convert Source Value to Base SI Unit",
                        "formula": f"x_SI = {value:.6g} × {f_from:.6g} = {si_mid:.8g} (SI base)",
                        "detail": f"Multiplying by the exact SI conversion factor ({f_from:.6g}) expresses the quantity in base SI units.",
                    },
                    {
                        "step": "3",
                        "title": f"Divide by Target Factor ({to_unit})",
                        "formula_html": f'<span class="tf-eq-grp">x_out = {frac("x_SI", f"factor({to_unit})")}</span><span class="tf-eq-grp">= {frac(f"{si_mid:.8g}", f"{f_to:.6g}")} = {live_result:.8g} {to_unit}</span>',
                        "detail_html": f"Equivalent shortcut ratio: 1 {from_unit} = {frac(f'{f_from:.6g}', f'{f_to:.6g}', small=True)} {to_unit} = {unit_ratio:.6g} {to_unit}.",
                    },
                ]

        except (UnitConversionError, KeyError, TypeError, ValueError) as exc:
            st.error(f"Conversion validation error: {exc}")

    with right_col:
        mode_note = "Interval (Delta T)" if (selected_dimension == "temperature" and st.session_state.get("unit_temp_mode") == "Temperature Difference (Delta T)") else "All Units"
        render_html(
            f"""
            <div class="tf-section-bar">
                <span>Equivalent Unit Spectrum</span>
                <span class="sub">{selected_dimension.title()} · {mode_note}</span>
            </div>
            """
        )

        rows_html = ""
        use_delta = (
            selected_dimension == "temperature"
            and st.session_state.get("unit_temp_mode") == "Temperature Difference (Delta T)"
        )
        for u_sym in available_units:
            try:
                conv_val = (
                    convert_temperature_difference(
                        value,
                        _delta_unit_map[from_unit],
                        _delta_unit_map[u_sym],
                    )
                    if use_delta
                    else convert(value, from_unit, u_sym)
                )
                row_class = "active" if u_sym == to_unit else ""
                marker = "Target" if u_sym == to_unit else ""
                rows_html += f"""
                <tr class="{row_class}">
                    <td>{u_sym}</td>
                    <td class="tf-mono">{conv_val:.8g}</td>
                    <td class="tf-mono">{conv_val:.3e}</td>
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

    if _uc_steps_to_render:
        render_solution_steps("Step-by-Step Solution (Unit Conversion)", _uc_steps_to_render)


# ============================================================
# PAGE 3: IDEAL GAS LAW
# ============================================================

elif page == "Ideal Gas Law":

    page_header(
        "Module 02 · Equation of State",
        "Ideal Gas Law Solver",
        "Solve for absolute pressure, volume, absolute temperature, or molar amount with SI input validation.",
        badge="PV = nRT · Z = 1",
    )

    render_html(
        """
        <div class="tf-section-bar">
            <span>Quick Reference Presets</span>
            <span class="sub">One-Click Standard &amp; Furnace Reference States</span>
        </div>
        """
    )

    with st.container(key="igl_presets"):
        pcol1, pcol2, pcol3, pcol4 = st.columns(4)
        with pcol1:
            st.button(
                "STP (273.15 K, 100 kPa)",
                width="stretch",
                on_click=apply_gas_preset,
                args=(100000.0, 0.022711, 273.15, 1.0),
            )
        with pcol2:
            st.button(
                "NTP (293.15 K, 101.3 kPa)",
                width="stretch",
                on_click=apply_gas_preset,
                args=(101325.0, 0.024055, 293.15, 1.0),
            )
        with pcol3:
            st.button(
                "SATP (298.15 K, 100 kPa)",
                width="stretch",
                on_click=apply_gas_preset,
                args=(100000.0, 0.024789, 298.15, 1.0),
            )
        with pcol4:
            st.button(
                "Furnace Zone (1800 K)",
                width="stretch",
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
            "Pressure": "Pressure (P)",
            "Volume": "Volume (V)",
            "Temperature": "Temperature (T)",
            "Amount of substance": "Amount of Substance (n)",
        }.get(x, x),
        key="gas_target",
    )

    gas_eq_map = {
        "Pressure": r"P = \frac{n R T}{V}",
        "Volume": r"V = \frac{n R T}{P}",
        "Temperature": r"T = \frac{P V}{n R}",
        "Amount of substance": r"n = \frac{P V}{R T}",
    }

    gas_ctrl_col, gas_info_col = st.columns([1.45, 1.0], gap="large")

    with gas_info_col:
        render_html(
            """
            <div class="tf-section-bar">
                <span>Governing Equation &amp; Basis</span>
                <span class="sub">TF-M01 · Ideal Gas EOS</span>
            </div>
            """
        )
        st.latex(gas_eq_map[target])
        render_html(
            f"""
            <div class="tf-eq-box">
                <strong>Model Assumptions &amp; SI Units</strong><br />
                - Compressibility factor assumed unity (<span class="tf-mono">Z = 1.0</span>).<br />
                - Molar gas constant <span class="tf-mono">R = {GAS_CONSTANT:.6f} {ufrac("J", "mol·K")}</span>.<br />
                - Inputs must remain strictly positive in SI units (<span class="tf-mono">Pa, m³, K, mol</span>).<br />
                - For dense gases or high-pressure CO₂ near critical conditions, compare against van der Waals EOS in the P-V Lab.
            </div>
            """
        )

    with gas_ctrl_col:
        render_html(
            f"""
            <div class="tf-section-bar">
                <span>Solver Inputs</span>
                <span class="sub">Solving for {target}</span>
            </div>
            """
        )

        if target == "Pressure":
            col1, col2, col3 = st.columns(3)
            with col1:
                amount = st.number_input(
                    "Amount of substance, n (mol)",
                    min_value=0.0,
                    key="pressure_amount",
                )
            with col2:
                temperature = st.number_input(
                    "Temperature, T (K)",
                    min_value=0.0,
                    key="pressure_temperature",
                )
            with col3:
                volume = st.number_input(
                    "Volume, V (m³)",
                    min_value=0.0,
                    format="%.8g",
                    key="pressure_volume",
                )

            p_clicked = st.button(
                "Calculate Pressure",
                type="primary",
                key="calculate_pressure_button",
                width="stretch",
            )
            if p_clicked:
                st.session_state["igl_last_target"] = "Pressure"
            if p_clicked or st.session_state.get("igl_last_target") == "Pressure":
                try:
                    result = calculate_pressure(
                        amount_mol=amount,
                        temperature_k=temperature,
                        volume_m3=volume,
                    )
                    if p_clicked:
                        log_calculation("Ideal Gas (P)", f"P = {result:.6g} Pa")
                    st.markdown('<div class="tf-result-reveal">', unsafe_allow_html=True)
                    r1, r2, r3 = st.columns(3)
                    with r1:
                        st.metric("Pressure (Pa)", f"{result:.8g} Pa")
                    with r2:
                        st.metric("Pressure (kPa)", f"{result / 1000:.6g} kPa")
                    with r3:
                        st.metric("Pressure (atm)", f"{result / 101325:.6g} atm")
                    st.markdown("</div>", unsafe_allow_html=True)
                    render_solution_steps(
                        "Step-by-Step Solution (Pressure P)",
                        [
                            {
                                "step": "1",
                                "title": "Identify Given SI Values",
                                "formula_html": f"n = {amount:.6g} mol, &nbsp; T = {temperature:.6g} K, &nbsp; V = {volume:.6g} m³, &nbsp; R = {GAS_CONSTANT:.5f} {ufrac('J', 'mol·K')}",
                                "detail": "Ensure all inputs use coherent SI base units before substituting.",
                            },
                            {
                                "step": "2",
                                "title": "Rearrange PV = nRT & Substitute",
                                "formula_html": f'<span class="tf-eq-grp">P = {frac("n · R · T", "V")}</span><span class="tf-eq-grp">= {frac(f"{amount:.6g} × {GAS_CONSTANT:.5f} × {temperature:.6g}", f"{volume:.6g}")} = {result:.8g} Pa</span>',
                                "detail_html": f"Dividing by 1,000 yields {result/1000:.6g} kPa; dividing by 101,325 {ufrac('Pa', 'atm')} yields {result/101325:.6g} atm.",
                            },
                        ],
                    )
                except (IdealGasError, TypeError, ValueError) as exc:
                    st.error(f"Calculation error: {exc}")

        elif target == "Volume":
            col1, col2, col3 = st.columns(3)
            with col1:
                amount = st.number_input(
                    "Amount of substance, n (mol)",
                    min_value=0.0,
                    key="volume_amount",
                )
            with col2:
                temperature = st.number_input(
                    "Temperature, T (K)",
                    min_value=0.0,
                    key="volume_temperature",
                )
            with col3:
                pressure = st.number_input(
                    "Absolute pressure, P (Pa)",
                    min_value=0.0,
                    key="volume_pressure",
                )

            v_clicked = st.button(
                "Calculate Volume",
                type="primary",
                key="calculate_volume_button",
                width="stretch",
            )
            if v_clicked:
                st.session_state["igl_last_target"] = "Volume"
            if v_clicked or st.session_state.get("igl_last_target") == "Volume":
                try:
                    result = calculate_volume(
                        amount_mol=amount,
                        temperature_k=temperature,
                        pressure_pa=pressure,
                    )
                    if v_clicked:
                        log_calculation("Ideal Gas (V)", f"V = {result:.6g} m³")
                    st.markdown('<div class="tf-result-reveal">', unsafe_allow_html=True)
                    r1, r2, r3 = st.columns(3)
                    with r1:
                        st.metric("Volume (m³)", f"{result:.8g} m³")
                    with r2:
                        st.metric("Volume (Liters)", f"{result * 1000:.6g} L")
                    with r3:
                        st.metric("Molar Volume (m³ per mol)", f"{result / amount:.6g}")
                    st.markdown("</div>", unsafe_allow_html=True)
                    render_solution_steps(
                        "Step-by-Step Solution (Volume V)",
                        [
                            {
                                "step": "1",
                                "title": "Identify Given SI Values",
                                "formula_html": f"n = {amount:.6g} mol, &nbsp; T = {temperature:.6g} K, &nbsp; P = {pressure:.6g} Pa, &nbsp; R = {GAS_CONSTANT:.5f} {ufrac('J', 'mol·K')}",
                                "detail": "Ideal gas assumption Z = 1.0 treats molecular volume as negligible.",
                            },
                            {
                                "step": "2",
                                "title": "Rearrange PV = nRT & Substitute",
                                "formula_html": f"V = {frac('n · R · T', 'P')} = {frac(f'{amount:.6g} × {GAS_CONSTANT:.5f} × {temperature:.6g}', f'{pressure:.6g}')} = {result:.8g} m³",
                                "detail_html": f"Since 1 m³ = 1,000 L, the gas occupies {result * 1000:.6g} Liters (molar volume Vₘ = {frac('V', 'n', small=True)} = {result/amount:.6g} {ufrac('m³', 'mol')}).",
                            },
                        ],
                    )
                except (IdealGasError, TypeError, ValueError) as exc:
                    st.error(f"Calculation error: {exc}")

        elif target == "Temperature":
            col1, col2, col3 = st.columns(3)
            with col1:
                pressure = st.number_input(
                    "Absolute pressure, P (Pa)",
                    min_value=0.0,
                    key="temperature_pressure",
                )
            with col2:
                volume = st.number_input(
                    "Volume, V (m³)",
                    min_value=0.0,
                    format="%.8g",
                    key="temperature_volume",
                )
            with col3:
                amount = st.number_input(
                    "Amount of substance, n (mol)",
                    min_value=0.0,
                    key="temperature_amount",
                )

            t_clicked = st.button(
                "Calculate Temperature",
                type="primary",
                key="calculate_temperature_button",
                width="stretch",
            )
            if t_clicked:
                st.session_state["igl_last_target"] = "Temperature"
            if t_clicked or st.session_state.get("igl_last_target") == "Temperature":
                try:
                    result = calculate_temperature(
                        pressure_pa=pressure,
                        volume_m3=volume,
                        amount_mol=amount,
                    )
                    if t_clicked:
                        log_calculation("Ideal Gas (T)", f"T = {result:.6g} K")
                    st.markdown('<div class="tf-result-reveal">', unsafe_allow_html=True)
                    r1, r2 = st.columns(2)
                    with r1:
                        st.metric("Absolute Temperature (K)", f"{result:.8g} K")
                    with r2:
                        st.metric("Celsius Scale (°C)", f"{result - 273.15:.6g} °C")
                    st.markdown("</div>", unsafe_allow_html=True)
                    render_solution_steps(
                        "Step-by-Step Solution (Temperature T)",
                        [
                            {
                                "step": "1",
                                "title": "Identify Given SI State Variables",
                                "formula_html": f"P = {pressure:.6g} Pa, &nbsp; V = {volume:.6g} m³, &nbsp; n = {amount:.6g} mol, &nbsp; R = {GAS_CONSTANT:.5f} {ufrac('J', 'mol·K')}",
                                "detail_html": f"Note that P·V has dimensions of Joules ({ufrac('N', 'm²')} × m³ = N·m = J).",
                            },
                            {
                                "step": "2",
                                "title": "Rearrange PV = nRT & Convert to Celsius",
                                "formula_html": f"T = {frac('P · V', 'n · R')} = {frac(f'{pressure:.6g} × {volume:.6g}', f'{amount:.6g} × {GAS_CONSTANT:.5f}')} = {result:.8g} K",
                                "detail": f"Subtracting the Kelvin zero offset (273.15) gives {result - 273.15:.6g} °C.",
                            },
                        ],
                    )
                except (IdealGasError, TypeError, ValueError) as exc:
                    st.error(f"Calculation error: {exc}")

        elif target == "Amount of substance":
            col1, col2, col3 = st.columns(3)
            with col1:
                pressure = st.number_input(
                    "Absolute pressure, P (Pa)",
                    min_value=0.0,
                    key="amount_pressure",
                )
            with col2:
                volume = st.number_input(
                    "Volume, V (m³)",
                    min_value=0.0,
                    format="%.8g",
                    key="amount_volume",
                )
            with col3:
                temperature = st.number_input(
                    "Temperature, T (K)",
                    min_value=0.0,
                    key="amount_temperature",
                )

            n_clicked = st.button(
                "Calculate Molar Amount",
                type="primary",
                key="calculate_amount_button",
                width="stretch",
            )
            if n_clicked:
                st.session_state["igl_last_target"] = "Amount of substance"
            if n_clicked or st.session_state.get("igl_last_target") == "Amount of substance":
                try:
                    result = calculate_amount(
                        pressure_pa=pressure,
                        volume_m3=volume,
                        temperature_k=temperature,
                    )
                    if n_clicked:
                        log_calculation("Ideal Gas (n)", f"n = {result:.6g} mol")
                    st.markdown('<div class="tf-result-reveal">', unsafe_allow_html=True)
                    r1, r2 = st.columns(2)
                    with r1:
                        st.metric("Amount of Substance (mol)", f"{result:.8g} mol")
                    with r2:
                        st.metric("Molecule Count (×10²³)", f"{result * 6.02214076:.6g}")
                    st.markdown("</div>", unsafe_allow_html=True)
                    render_solution_steps(
                        "Step-by-Step Solution (Molar Amount n)",
                        [
                            {
                                "step": "1",
                                "title": "Identify Given SI Variables",
                                "formula_html": f"P = {pressure:.6g} Pa, &nbsp; V = {volume:.6g} m³, &nbsp; T = {temperature:.6g} K",
                                "detail": "Temperature MUST be absolute Kelvin so ratio scaling stays physically valid.",
                            },
                            {
                                "step": "2",
                                "title": "Rearrange PV = nRT & Apply Avogadro Constant",
                                "formula_html": f"n = {frac('P · V', 'R · T')} = {frac(f'{pressure:.6g} × {volume:.6g}', f'{GAS_CONSTANT:.5f} × {temperature:.6g}')} = {result:.8g} mol",
                                "detail": f"Multiplying n by N_A = 6.02214 × 10²³ mol⁻¹ yields {result * 6.02214076:.6g} × 10²³ gas molecules.",
                            },
                        ],
                    )
                except (IdealGasError, TypeError, ValueError) as exc:
                    st.error(f"Calculation error: {exc}")


# ============================================================
# PAGE 4: SENSIBLE HEAT
# ============================================================

elif page == "Sensible Heat":

    page_header(
        "Module 03 · Thermal Energy",
        "Sensible Heat Calculator",
        "Estimate enthalpy change for a single-phase material with constant specific heat capacity.",
        badge="ΔH = mcₚΔT",
    )

    heat_col1, heat_col2 = st.columns([1.05, 1.0], gap="large")

    with heat_col1:
        render_html(
            """
            <div class="tf-section-bar">
                <span>Material &amp; Temperature Inputs</span>
                <span class="sub">SI Units (kg, J/(kg·K), K)</span>
            </div>
            """
        )

        m_col, cp_col = st.columns(2)
        with m_col:
            mass_kg = st.number_input(
                "Mass, m (kg)",
                min_value=0.0,
                value=1.0,
                step=0.1,
                key="sensible_mass_kg",
            )
        with cp_col:
            specific_heat = st.number_input(
                "Specific Heat Capacity, cₚ (J/(kg·K))",
                min_value=0.0,
                value=500.0,
                step=10.0,
                key="sensible_cp",
            )

        t1_col, t2_col = st.columns(2)
        with t1_col:
            initial_temp = st.number_input(
                "Initial Temperature, T₁ (K)",
                min_value=0.0,
                value=298.15,
                step=10.0,
                key="sensible_initial_temp_k",
            )
        with t2_col:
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
            width="stretch",
            key="calculate_sensible_heat_button",
        )
        if calculate_sensible:
            st.session_state["sh_calculated"] = True

    with heat_col2:
        render_html(
            """
            <div class="tf-section-bar">
                <span>Governing Equation &amp; Assumptions</span>
                <span class="sub">Model TF-M02</span>
            </div>
            """
        )
        st.latex(r"\Delta H = m \, c_p \, (T_2 - T_1)")
        render_html(
            """
            <div class="tf-eq-box">
                <strong>Model Assumptions</strong><br />
                - Specific heat capacity cₚ remains constant over [T₁, T₂].<br />
                - No phase transformation or chemical reaction occurs inside the interval.<br />
                - Positive ΔH indicates sensible energy uptake; negative ΔH indicates cooling.<br />
                - ΔH equals reversible heat only in a constant-pressure, zero-shaft-work system.
            </div>
            """
        )

    if calculate_sensible or st.session_state.get("sh_calculated", False):
        try:
            result = calculate_sensible_heat(
                mass_kg=mass_kg,
                specific_heat_j_kg_k=specific_heat,
                initial_temperature_k=initial_temp,
                final_temperature_k=final_temp,
            )
            delta_t = final_temp - initial_temp
            if calculate_sensible:
                log_calculation("Sensible Heat", f"ΔH = {result:.6g} J (ΔT = {delta_t:+.2f} K)")

            st.markdown('<div class="tf-result-reveal">', unsafe_allow_html=True)
            render_html(
                """
                <div class="tf-section-bar">
                    <span>Calculation Result &amp; Thermal Path</span>
                    <span class="sub">Constant-cₚ Integration</span>
                </div>
                """
            )
            result_col1, result_col2, result_col3 = st.columns(3, gap="medium")
            with result_col1:
                st.metric("Enthalpy Change (J)", f"{result:.8g} J")
            with result_col2:
                st.metric("Enthalpy Change (kJ)", f"{result / 1000:.8g} kJ")
            with result_col3:
                st.metric("Temperature Step ΔT", f"{delta_t:+.4g} K")

            if result > 0:
                st.success("Enthalpy increased across [T₁, T₂] (endothermic sensible heating).")
            elif result < 0:
                st.info("Enthalpy decreased across [T₁, T₂] (sensible cooling).")
            else:
                st.info("Zero sensible enthalpy change because T₁ equals T₂.")

            # Illustrate linear constant-cp enthalpy ramp H(T) - H(T1)
            if delta_t != 0:
                n_pts = 25
                t_path = [initial_temp + (delta_t * i / (n_pts - 1)) for i in range(n_pts)]
                h_path_kj = [(mass_kg * specific_heat * (t_val - initial_temp)) / 1000.0 for t_val in t_path]
                sh_fig = go.Figure()
                sh_fig.add_trace(
                    go.Scatter(
                        x=t_path,
                        y=h_path_kj,
                        mode="lines+markers",
                        name="Relative Enthalpy H(T) - H(T₁)",
                        line=dict(color=get_active_palette(active_theme)["copper"], width=3),
                        marker=dict(size=5, color=get_active_palette(active_theme)["amber"]),
                        hovertemplate="T = %{x:.2f} K<br>ΔH(T) = %{y:.4f} kJ<extra></extra>",
                    )
                )
                apply_editorial_plotly_layout(
                    sh_fig,
                    title="Sensible Enthalpy Trajectory under Constant Specific Heat (TF-M02)",
                    xaxis_title="Temperature, T (K)",
                    yaxis_title="Cumulative Enthalpy Change, ΔH (kJ)",
                    height=310,
                    margin=dict(l=16, r=16, t=54, b=36),
                    theme_mode=active_theme,
                )
                st.plotly_chart(
                    sh_fig,
                    width="stretch",
                    theme=None,
                    config={"displaylogo": False, "responsive": True},
                    key="sensible_heat_chart",
                )
            st.markdown("</div>", unsafe_allow_html=True)

            render_solution_steps(
                "Step-by-Step Solution (Sensible Enthalpy TF-M02)",
                [
                    {
                        "step": "1",
                        "title": "Compute Temperature Interval ΔT",
                        "formula": f"ΔT = T₂ - T₁ = {final_temp:.4g} K - {initial_temp:.4g} K = {delta_t:+.4g} K",
                        "detail": "Note that ΔT in Kelvin equals ΔT in Celsius in magnitude.",
                    },
                    {
                        "step": "2",
                        "title": "Multiply Mass, Specific Heat, and ΔT",
                        "formula_html": f"ΔH = m × cₚ × ΔT = ({mass_kg:.4g} kg) × ({specific_heat:.6g} {ufrac('J', 'kg·K')}) × ({delta_t:+.4g} K) = {result:.8g} J",
                        "detail_html": f"Converting to kilojoules gives ΔH = {frac(f'{result:.8g} J', '1000', small=True)} = {result / 1000:.8g} kJ.",
                    },
                ],
                takeaway="Linear plot confirms constant-cp assumption; real high-temperature metallurgy must integrate cp(T) polynomials or phase-change latent heats across transformations.",
            )

            st.caption(
                "Model TF-M02 assumes constant cₚ and single-phase behavior. For temperature-dependent reaction enthalpy, use Blast Furnace Studio."
            )
        except (SensibleHeatError, TypeError, ValueError) as exc:
            st.error(f"Calculation error: {exc}")


# ============================================================
# PAGE 5: SIMULATION LAB
# ============================================================

elif page == "Simulation Lab":

    page_header(
        "Module 04 · Thermal Simulation Framework",
        "Thermal Simulation Lab",
        "Inspect programmed furnace thermal cycles and lumped-capacitance convective transients.",
        badge="SIMULATION ENGINE",
    )

    sim_catalog = get_simulation_catalog()
    registered_models = sim_catalog.list_all()
    model_names = ", ".join(m.model_id for m in registered_models)

    mode = st.radio(
        "Simulation Model Selection",
        [
            "Programmed Thermal Cycle",
            "Transient Heat Transfer",
        ],
        horizontal=True,
        key="thermal_simulation_mode",
    )

    render_html(
        f"""
        <div class="tf-section-bar">
            <span>Active Simulation Registry</span>
            <span class="sub">{len(registered_models)} Registered Models: {model_names}</span>
        </div>
        """
    )

    if mode == "Programmed Thermal Cycle":

        control_col, result_col = st.columns([1.0, 2.35], gap="large")

        with control_col:
            render_html(
                """
                <div class="tf-section-bar">
                    <span>1 · Input Parameters</span>
                    <span class="sub">ThermalProfileModel</span>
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

            log_cycle_btn = st.button(
                "Log Cycle Summary to Ledger",
                width="stretch",
                key="sim_log_cycle_btn",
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

            if log_cycle_btn:
                log_calculation(
                    "Thermal Cycle",
                    f"{initial_temp:.0f}->{target_temp:.0f} °C ({profile.total_duration_min:.1f} min)",
                )
                st.rerun()

            with result_col:
                render_html(
                    """
                    <div class="tf-section-bar">
                        <span>2 · Execution &amp; Cycle Monitor</span>
                        <span class="sub">Deterministic Piecewise Integration</span>
                    </div>
                    """
                )
                st.progress(100, text=f"Execution Complete: {len(profile.time_min)} evaluated trajectory points")

                metric1, metric2, metric3, metric4 = st.columns(4)
                metric1.metric("Heating", f"{profile.heating_duration_min:.1f} min")
                metric2.metric("Holding", f"{profile.holding_duration_min:.1f} min")
                metric3.metric("Cooling", f"{profile.cooling_duration_min:.1f} min")
                metric4.metric("Total Cycle", f"{profile.total_duration_min:.1f} min")

                figure = create_thermal_cycle_figure(
                    profile,
                    target_temperature_c=target_temp,
                    theme_mode=active_theme,
                )

                st.plotly_chart(
                    figure,
                    width="stretch",
                    theme=None,
                    config={"displaylogo": False, "responsive": True},
                    key="thermal_cycle_chart",
                )

                st.caption(
                    f"{len(profile.time_min)} sampled points · "
                    f"Initial: {initial_temp:.1f} °C · "
                    f"Target: {target_temp:.1f} °C"
                )

                thermal_cycle_csv = simulation_to_csv(
                    time_values=profile.time_min,
                    value_columns={
                        "temperature": profile.temperature_c,
                    },
                    time_column="time",
                    time_unit="min",
                    value_units={"temperature": "°C"},
                )

                st.download_button(
                    label="Download Thermal Cycle CSV",
                    data=thermal_cycle_csv,
                    file_name="thermoforge_thermal_cycle.csv",
                    mime="text/csv",
                    key="download_thermal_cycle_csv",
                    width="stretch",
                )

                delta_cycle = abs(target_temp - initial_temp)
                render_solution_steps(
                    "Step-by-Step Solution (Programmed Cycle Timing)",
                    [
                        {
                            "step": "1",
                            "title": "Compute Heating & Cooling Ramp Durations",
                            "formula_html": (
                                f"t_heat = {frac('|T₂ - T₁|', 'r_heat')} = {frac(f'{delta_cycle:.1f}', f'{heating_rate:.2f}')} = {profile.heating_duration_min:.2f} min &nbsp; | &nbsp; "
                                f"t_cool = {frac('ΔT', 'r_cool')} = {frac(f'{delta_cycle:.1f}', f'{cooling_rate:.2f}')} = {profile.cooling_duration_min:.2f} min"
                            ),
                            "detail_html": f"Constant ramp rate assumes linear furnace temperature change {frac('dT', 'dt', small=True)} = ±r.",
                        },
                        {
                            "step": "2",
                            "title": "Sum All Piecewise Segments",
                            "formula": (
                                f"t_total = t_heat + t_hold + t_cool = {profile.heating_duration_min:.1f} + {profile.holding_duration_min:.1f} + {profile.cooling_duration_min:.1f} = {profile.total_duration_min:.1f} min"
                            ),
                            "detail": f"Discretized across {len(profile.time_min)} trajectory sample points at step Δt = {time_step} min.",
                        },
                    ],
                )

            st.info(
                "MODEL VALIDATION NOTICE: This is an idealized programmed thermal profile. Real furnace response includes thermal lag and wall losses."
            )

            with st.expander("View model assumptions and limitations"):
                st.markdown(
                    """
                    **Model assumptions**

                    - Heating and cooling rates are constant.
                    - The material is assumed to track the programmed temperature instantly.

                    **Current limitations**

                    - Furnace thermal inertia is not modeled.
                    - Heat loss to the surroundings is not included.
                    - Temperature gradients within the material are not modeled.
                    - Phase transformations and reaction kinetics are excluded.

                    **Engineering note**

                    Use this simulation for thermal process-profile exploration. It is not a validated prediction of real furnace behavior.
                    """
                )

        except ValueError as exc:
            st.error(f"Invalid simulation parameters: {exc}")

    else:

        input_col, output_col = st.columns([1.0, 2.35], gap="large")

        with input_col:
            render_html(
                """
                <div class="tf-section-bar">
                    <span>1 · Input Parameters</span>
                    <span class="sub">HeatTransferModel (TF-M04)</span>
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

            log_ht_btn = st.button(
                "Log Transient Run to Ledger",
                width="stretch",
                key="sim_log_ht_btn",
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

            if log_ht_btn:
                log_calculation(
                    "Heat Transfer",
                    f"τ = {result.time_constant_s:.1f} s, T_end = {result.temperature_c[-1]:.1f} °C",
                )
                st.rerun()

            with output_col:
                render_html(
                    """
                    <div class="tf-section-bar">
                        <span>2 · Execution &amp; Transient Response</span>
                        <span class="sub">Analytical Lumped-Capacitance Solution</span>
                    </div>
                    """
                )
                st.progress(100, text=f"Analytical Evaluation Complete: {len(result.time_s)} time steps (tau = {result.time_constant_s:.2f} s)")

                metric1, metric2, metric3, metric4 = st.columns(4)
                metric1.metric("Time Constant τ", f"{result.time_constant_s:.2f} s")
                metric2.metric("Final Temp", f"{result.temperature_c[-1]:.2f} °C")
                metric3.metric("Initial Temp", f"{result.temperature_c[0]:.2f} °C")
                metric4.metric("Ambient Temp", f"{result.ambient_temperature_c:.2f} °C")

                figure = go.Figure()
                figure.add_trace(
                    go.Scatter(
                        x=result.time_s,
                        y=result.temperature_c,
                        mode="lines",
                        name="Object Temperature T(t)",
                        line=dict(color=get_active_palette(active_theme)["copper"], width=3),
                        fill="tozeroy",
                        fillcolor="rgba(180, 131, 90, 0.09)",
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
                    line_color=get_active_palette(active_theme)["amber"],
                    annotation_text=f"Ambient Temperature ({result.ambient_temperature_c:.1f} °C)",
                )

                apply_editorial_plotly_layout(
                    figure,
                    title="Lumped-Capacitance Transient Temperature Response",
                    xaxis_title="Elapsed Time, t (s)",
                    yaxis_title="Temperature, T (°C)",
                    height=380,
                    margin=dict(l=28, r=38, t=58, b=40),
                    theme_mode=active_theme,
                )

                st.plotly_chart(
                    figure,
                    width="stretch",
                    theme=None,
                    config={"displaylogo": False, "responsive": True},
                    key="transient_heat_transfer_chart",
                )

                st.caption(
                    f"{len(result.time_s)} data points · "
                    f"Duration: {result.duration_s:.1f} s · "
                    f"Settling (~5τ): {5.0 * result.time_constant_s:.1f} s"
                )

                ht_csv = simulation_to_csv(
                    time_values=result.time_s,
                    value_columns={"temperature": result.temperature_c},
                    time_column="time",
                    time_unit="s",
                    value_units={"temperature": "°C"},
                )
                st.download_button(
                    label="Download Transient Heat Transfer CSV",
                    data=ht_csv,
                    file_name="thermoforge_heat_transfer.csv",
                    mime="text/csv",
                    key="download_heat_transfer_csv",
                    width="stretch",
                )

                exp_factor = math.exp(-duration_ht / result.time_constant_s)
                render_solution_steps(
                    "Step-by-Step Solution (Lumped-Capacitance Transient)",
                    [
                        {
                            "step": "1",
                            "title": "Compute Thermal Time Constant (τ)",
                            "formula_html": (
                                f"τ = {frac('m × cₚ', 'h × A')} = {frac(f'{mass_ht:.3g} × {specific_heat_ht:.5g}', f'{coefficient_ht:.4g} × {area_ht:.4g}')} = {result.time_constant_s:.2f} s"
                            ),
                            "detail": "τ measures thermal inertia (heat capacity) divided by surface convective conductance.",
                        },
                        {
                            "step": "2",
                            "title": "Evaluate Exponential Approach to Ambient T∞",
                            "formula_html": (
                                f"T({duration_ht:.0f} s) = {ambient_temp_ht:.1f} + ({initial_temp_ht:.1f} - {ambient_temp_ht:.1f}) · exp(-{frac(f'{duration_ht:.0f}', f'{result.time_constant_s:.2f}')}) = {result.temperature_c[-1]:.2f} °C"
                            ),
                            "detail_html": f"Exponential decay factor exp(-{frac('t', 'τ', small=True)}) = {exp_factor:.4f}; 99.3% equilibration occurs near 5τ = {5.0 * result.time_constant_s:.1f} s.",
                        },
                    ],
                )

            st.info(
                "LUMPED-CAPACITANCE MODEL: Assumes uniform internal temperature, constant properties, "
                "constant ambient temperature, and convection-only heat exchange. Radiation, internal gradients, "
                "and phase transformations are omitted."
            )

            with st.expander("View governing equation and assumptions"):
                st.latex(
                    r"T(t)=T_\infty+(T_0-T_\infty)\exp\!\left(-\frac{t}{\tau}\right)"
                )
                st.latex(r"\tau=\frac{mc_p}{hA}")
                st.markdown(
                    r"""
                    The model evaluates the closed-form analytical solution for a spatially isothermal body
                    exchanging convective heat with a constant-temperature environment.

                    **Validity:** Lumped capacitance is physically appropriate when internal conduction resistance
                    is small relative to surface convection ($\mathrm{Bi} = \frac{h \, L_c}{k} < 0.1$). Because `L_c` and `k` are not
                    supplied here, verify Biot applicability independently.
                    """
                )

        except ValueError as exc:
            st.error(f"Invalid heat-transfer parameters: {exc}")


elif page == "Visualizer":

    render_pv_visualizer_page(page_header, log_calculation, theme_mode=active_theme)


elif page == "Blast Furnace Studio":

    render_blast_furnace_studio_page(page_header, log_calculation, theme_mode=active_theme)


elif page == "Blast Furnace 3D":

    page_header(
        "Module 07 · Interactive Research Facility & Conceptual 3D Anatomy",
        "Blast Furnace 3D Workspace",
        "Explore the 5-zone metallurgical facility as a third-person researcher or inspect the classic conceptual cutaway sequence.",
        badge="CONCEPTUAL 3D",
    )

    st.session_state.setdefault("bf3d_workspace_mode", "simulator")
    mode_c1, mode_c2 = st.columns(2, gap="small")
    with mode_c1:
        if st.button(
            "Facility Research Simulator (3rd-Person)",
            key="bf3d_mode_simulator",
            type="primary" if st.session_state["bf3d_workspace_mode"] == "simulator" else "secondary",
            width="stretch",
        ):
            st.session_state["bf3d_workspace_mode"] = "simulator"
            st.rerun()
    with mode_c2:
        if st.button(
            "Classic Anatomy & 8-Stage Viewer",
            key="bf3d_mode_classic",
            type="primary" if st.session_state["bf3d_workspace_mode"] == "classic" else "secondary",
            width="stretch",
        ):
            st.session_state["bf3d_workspace_mode"] = "classic"
            st.rerun()

    st.info(
        "EDUCATIONAL VISUALIZATION NOTICE: Geometry, gas streamlines, burden descent, and thermal highlights "
        "in Blast Furnace 3D are illustrative conceptual visuals and are not coupled to CFD or validated plant telemetry."
    )

    if st.session_state["bf3d_workspace_mode"] == "classic":
        render_blast_furnace_3d(height=840)
    else:
        render_blast_furnace_research_page(
            researcher_name=_auth_nickname,
            owner_email=_auth_email,
            secrets=_get_safe_secrets(),
        )


elif page == "Founder":

    render_founder_page(page_header)


# ============================================================
# PAGE 9: DOCUMENTATION
# ============================================================

elif page == "Documentation":

    page_header(
        "System Reference & Traceability",
        "Architecture, Models & Standards",
        "Governing equations, explicit assumptions, unit standards, NIST-JANAF provenance, and known model boundaries.",
        badge="THERMOFORGE V1 DOCS",
    )

    d1, d2 = st.columns(2, gap="medium")

    with d1:
        render_html(
            f"""
            <div class="tf-card" style="min-height: 205px;">
                <div>
                    <div class="tf-card-head">
                        <span class="tf-card-tag">Scope &amp; Architecture</span>
                    </div>
                    <h3>Deterministic Scientific Bench</h3>
                    <p>
                        ThermoForge isolates physical computation inside <code class="tf-mono">thermoforge/</code> (unit conversion,
                        ideal/real gas equations, sensible heat, simulation registry &amp; executor, mass/energy conservation,
                        and NIST-JANAF equilibrium tables) away from Streamlit UI rendering.
                    </p>
                </div>
                <div class="tf-card-meta">
                    <div>Standards<strong>BIPM SI · DOI 10.18434/T42S31</strong></div>
                    <div>Gas Constant<strong>8.314462618 {ufrac("J", "mol·K")}</strong></div>
                </div>
            </div>
            <div class="tf-card" style="min-height: 225px;">
                <div>
                    <div class="tf-card-head">
                        <span class="tf-card-tag">Assumptions &amp; Limitations</span>
                    </div>
                    <h3>Model Scope Disclosures</h3>
                    <p>
                        - Ideal Gas Law assumes compressibility factor Z = 1.0.<br />
                        - Sensible Heat (TF-M02) assumes constant cₚ and single phase.<br />
                        - Thermal Cycle Simulation assumes zero thermal lag.<br />
                        - Lumped-Capacitance assumes uniform internal temperature (Bi = {frac("h · L_c", "k", small=True)} &lt; 0.1).<br />
                        - Steady-state BF mass/heat balance uses a 1 tHM, 298.15 K reference basis; 3D viewers require online CDN access for Three.js.<br />
                        - Missing JANAF species (such as CaSiO₃) remain explicitly blocked rather than fabricated.
                    </p>
                </div>
            </div>
            """
        )

    with d2:
        render_html(
            """
            <div class="tf-card" style="min-height: 445px;">
                <div>
                    <div class="tf-card-head">
                        <span class="tf-card-tag">Implemented Modules</span>
                    </div>
                    <h3>Workstation Capabilities</h3>
                    <p>
                        <strong>1. Unit Converter:</strong> Enforces dimensional homogeneity across 7 quantities
                        including offset-aware absolute temperature and pure interval Delta T conversions.<br /><br />
                        <strong>2. Ideal Gas &amp; Sensible Heat:</strong> Solves PV = nRT and ΔH = m cₚ ΔT with stacked
                        fraction step-by-step derivations and single-phase enthalpy path plots.<br /><br />
                        <strong>3. Simulation Lab:</strong> Executes ThermalProfileModel and HeatTransferModel with CSV
                        export and full parameter validation.<br /><br />
                        <strong>4. P-V Process Lab:</strong> Computes quasi-static boundary work ∫P dV, Carnot and Otto
                        cycles, and van der Waals EOS deviation.<br /><br />
                        <strong>5. Blast Furnace Studio &amp; 3D:</strong> Pairs NIST-JANAF SRD 13 reaction data, closed
                        elemental Mass &amp; First-Law Heat Balances, and 3-style Sankey thermal flow diagrams with
                        interactive Three.js cutaways and the 8-stage conceptual animation.
                    </p>
                </div>
            </div>
            """
        )


# ============================================================
# FOOTER
# ============================================================

render_footer(_auth_nickname)

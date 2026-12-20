import base64
from datetime import datetime
from html import escape
import importlib
import json
import math
from pathlib import Path
import sys
from typing import Any

_PROJECT_ROOT = str(Path(__file__).resolve().parents[1])
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)


def _refresh_stale_app_submodules() -> None:
    """Reload local app/auth submodules when their source files changed on disk (fixes Streamlit Cloud hot-reload cache)."""
    tracked = sys.modules.setdefault("_tf_reloader_mtimes", {})
    # A running Cloud process can retain the old bridge and its imported Auth
    # classes even on the first run that tracks these modules.
    bridge = sys.modules.get("app.ui.cloud_session")
    reload_auth = bridge is not None and not hasattr(bridge, "render_signup_wait")
    auth_modules = ("thermoforge.auth.cloud", "app.ui.cloud_session", "app.ui.auth_page")
    watch_names = (
        "thermoforge.auth.session",
        "thermoforge.auth.cloud",
        "app.ui.cloud_session",
        "thermoforge.auth",
        "app.ui.theme",
        "app.ui.auth_page",
        "app.studios.lab",
        "app.studios.founder_page",
        "app.studios.pv_visualizer_page",
        "app.studios.blast_furnace_research_page",
        "app.studios.blast_furnace_studio_page",
        "app.visualizations.blast_furnace_3d",
    )
    for mod_name in watch_names:
        mod = sys.modules.get(mod_name)
        if mod is None:
            mod = importlib.import_module(mod_name)
        mod_file = getattr(mod, "__file__", None)
        if not mod_file:
            continue
        try:
            source = Path(mod_file)
            version = source.stat().st_mtime_ns
            if mod_name == "app.studios.lab":
                version = (
                    version,
                    *(source.with_name(name).stat().st_mtime_ns for name in (
                        "processCatalog.mjs", "engineering.mjs",
                        "experiments.mjs", "analysis.mjs", "imports.mjs", "directory.mjs", "cloud.mjs",
                        "workspace.mjs", "lab.html", "lab.css", "courses.json",
                    )),
                )
            if mod_name == "app.ui.cloud_session":
                version = (
                    version,
                    source.with_name("session.mjs").stat().st_mtime_ns,
                    source.with_name("signup_wait.mjs").stat().st_mtime_ns,
                )
        except OSError:
            continue
        prev = tracked.get(mod_name)
        changed = prev is not None and version != prev
        if mod_name == "thermoforge.auth.cloud" and changed:
            reload_auth = True
        if (
            changed
            or (reload_auth and mod_name in auth_modules)
            or (mod_name == "app.studios.lab" and "plant" not in getattr(mod, "_images", {}))
        ):
            importlib.reload(mod)
        tracked[mod_name] = version


_refresh_stale_app_submodules()

import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from app.visualizations.blast_furnace_3d import render_blast_furnace_3d
from app.studios.blast_furnace_research_page import render_blast_furnace_research_page
from app.studios.blast_furnace_studio_page import render_blast_furnace_studio_page
from app.studios.founder_page import render_founder_page
from app.studios.pv_visualizer_page import render_pv_visualizer_page
from app.studios.solution_steps import frac, render_solution_steps, ufrac
from app.ui.auth_page import render_auth_gate
from thermoforge.auth.cloud import CloudAuth, cloud_config
from app.ui.theme import (
    NAV_MOBILE_LABELS,
    NAV_ROUTE_KEYS,
    THERMOFORGE_WORKSTATION_CSS,
    apply_editorial_plotly_layout,
    get_active_palette,
    get_workstation_css,
)
from thermoforge.auth import (
    AuthUser,
    build_auth_service,
    create_session_token,
    resolve_session_secret,
    verify_session_token,
)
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

_PAGE_ICON_PATH = Path(_PROJECT_ROOT) / "assets" / "visuals" / "thermoforge_logo_48.png"

st.set_page_config(
    page_title="ThermoForge",
    page_icon=str(_PAGE_ICON_PATH) if _PAGE_ICON_PATH.is_file() else ":material/local_fire_department:",
    layout="wide",
    initial_sidebar_state="auto",
)

CALCULATION_MODULES: tuple[str, ...] = (
    "Unit Converter",
    "Ideal Gas Law",
    "Sensible Heat",
    "Simulation Lab",
    "Engineering Visualizer",
    "ThermoForge Lab",
)

SIMULATION_3D_MODULES: tuple[str, ...] = (
    "Blast Furnace Studio",
    "Blast Furnace 3D",
)

_PARENT_SLUGS: dict[str, str] = {
    "Overview": "overview",
    "Calculation": "calculation",
    "3D Simulation": "3d-simulation",
    "Scientific Reference": "scientific-reference",
    "Founder": "founder",
}

_MODULE_SLUGS: dict[str, str] = {
    "Unit Converter": "unit-converter",
    "Ideal Gas Law": "ideal-gas-law",
    "Sensible Heat": "sensible-heat",
    "Simulation Lab": "simulation-lab",
    "Engineering Visualizer": "engineering-visualizer",
    "ThermoForge Lab": "thermoforge-lab",
    "Blast Furnace Studio": "blast-furnace-studio",
    "Blast Furnace 3D": "blast-furnace-3d",
}

_ROUTE_ALIAS_MAP: dict[str, tuple[str, str | None]] = {
    "overview": ("Overview", None),
    "nav_overview": ("Overview", None),
    "calculation": ("Calculation", "Unit Converter"),
    "nav_calculation": ("Calculation", "Unit Converter"),
    "unit converter": ("Calculation", "Unit Converter"),
    "unit-converter": ("Calculation", "Unit Converter"),
    "nav_unit_converter": ("Calculation", "Unit Converter"),
    "ideal gas law": ("Calculation", "Ideal Gas Law"),
    "ideal-gas-law": ("Calculation", "Ideal Gas Law"),
    "nav_ideal_gas": ("Calculation", "Ideal Gas Law"),
    "sensible heat": ("Calculation", "Sensible Heat"),
    "sensible-heat": ("Calculation", "Sensible Heat"),
    "nav_sensible_heat": ("Calculation", "Sensible Heat"),
    "simulation lab": ("Calculation", "Simulation Lab"),
    "simulation-lab": ("Calculation", "Simulation Lab"),
    "nav_simulation_lab": ("Calculation", "Simulation Lab"),
    "visualizer": ("Calculation", "Engineering Visualizer"),
    "engineering visualizer": ("Calculation", "Engineering Visualizer"),
    "engineering-visualizer": ("Calculation", "Engineering Visualizer"),
    "nav_visualizer": ("Calculation", "Engineering Visualizer"),
    "thermoforge lab": ("Calculation", "ThermoForge Lab"),
    "thermoforge-lab": ("Calculation", "ThermoForge Lab"),
    "3d simulation": ("3D Simulation", "Blast Furnace Studio"),
    "3d-simulation": ("3D Simulation", "Blast Furnace Studio"),
    "nav_simulation_3d": ("3D Simulation", "Blast Furnace Studio"),
    "blast furnace studio": ("3D Simulation", "Blast Furnace Studio"),
    "blast-furnace-studio": ("3D Simulation", "Blast Furnace Studio"),
    "nav_bf_studio": ("3D Simulation", "Blast Furnace Studio"),
    "blast furnace 3d": ("3D Simulation", "Blast Furnace 3D"),
    "blast-furnace-3d": ("3D Simulation", "Blast Furnace 3D"),
    "nav_bf_3d": ("3D Simulation", "Blast Furnace 3D"),
    "documentation": ("Scientific Reference", None),
    "scientific reference": ("Scientific Reference", None),
    "scientific references": ("Scientific Reference", None),
    "scientific-reference": ("Scientific Reference", None),
    "scientific-references": ("Scientific Reference", None),
    "nav_documentation": ("Scientific Reference", None),
    "founder": ("Founder", None),
    "nav_founder": ("Founder", None),
}

def _safe_request_cookies() -> dict[str, str]:
    try:
        raw = getattr(st, "context", None)
        cookies = getattr(raw, "cookies", None) if raw is not None else None
        if cookies is not None:
            return {str(k): str(v) for k, v in cookies.items()}
    except Exception:
        pass
    return {}


if "auth_user" not in st.session_state:
    st.session_state["auth_user"] = None
if "calc_history" not in st.session_state:
    st.session_state["calc_history"] = []
if "activity_log" not in st.session_state:
    st.session_state["activity_log"] = []
if "tf_theme_mode" not in st.session_state:
    _cookie_theme = _safe_request_cookies().get("tf_theme_mode", "").strip().lower()
    st.session_state["tf_theme_mode"] = _cookie_theme if _cookie_theme in ("dark", "light") else "dark"
if "overview_show_all_modules" not in st.session_state:
    st.session_state["overview_show_all_modules"] = False
if "main_navigation" not in st.session_state:
    st.session_state["main_navigation"] = "Overview"
if "calc_sub_module" not in st.session_state:
    st.session_state["calc_sub_module"] = "Unit Converter"
if "sim3d_sub_module" not in st.session_state:
    st.session_state["sim3d_sub_module"] = "Blast Furnace Studio"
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


def _write_route_query_params(parent_page: str, sub_module: str | None) -> None:
    """Sync canonical page/module query parameters without clobbering unrelated params."""
    p_slug = _PARENT_SLUGS.get(parent_page, "overview")
    m_slug = _MODULE_SLUGS.get(sub_module or "", "") if parent_page in ("Calculation", "3D Simulation") else ""
    try:
        st.query_params["page"] = p_slug
        if m_slug:
            st.query_params["module"] = m_slug
        elif "module" in st.query_params:
            del st.query_params["module"]
        if "nav" in st.query_params:
            del st.query_params["nav"]
    except Exception:
        pass
    st.session_state["_tf_last_qp_tuple"] = (p_slug, m_slug)


def resolve_incoming_query_params() -> None:
    """Synchronize URL query params (including legacy slugs & Back/Forward) into session state."""
    try:
        qp_page = str(st.query_params.get("page", "") or "").strip()
        qp_mod = str(st.query_params.get("module", "") or "").strip()
        qp_nav = str(st.query_params.get("nav", "") or "").strip()
    except Exception:
        return

    raw_tuple = (qp_page, qp_mod or qp_nav)
    if raw_tuple == ("", ""):
        if "_tf_last_qp_tuple" not in st.session_state:
            st.session_state["_tf_last_qp_tuple"] = ("", "")
        return

    if st.session_state.get("_tf_last_qp_tuple") == raw_tuple:
        return

    # Child module parameter beats parent default when both are supplied cleanly
    lookup_key = (qp_mod or qp_page or qp_nav).strip().lower().replace("_", " ")
    lookup_slug = (qp_mod or qp_page or qp_nav).strip().lower()
    resolved = _ROUTE_ALIAS_MAP.get(lookup_slug) or _ROUTE_ALIAS_MAP.get(lookup_key)
    if resolved is None and qp_page:
        p_key = qp_page.strip().lower()
        resolved = _ROUTE_ALIAS_MAP.get(p_key) or _ROUTE_ALIAS_MAP.get(p_key.replace("_", " "))

    if resolved is not None:
        parent_page, child_mod = resolved
        st.session_state["main_navigation"] = parent_page
        if parent_page == "Calculation":
            st.session_state["calc_sub_module"] = child_mod or "Unit Converter"
        elif parent_page == "3D Simulation":
            st.session_state["sim3d_sub_module"] = child_mod or "Blast Furnace Studio"
        _write_route_query_params(
            parent_page,
            st.session_state.get("calc_sub_module")
            if parent_page == "Calculation"
            else (st.session_state.get("sim3d_sub_module") if parent_page == "3D Simulation" else None),
        )
    else:
        st.session_state["_tf_last_qp_tuple"] = raw_tuple


def navigate_to(target_page: str, target_module: str | None = None) -> None:
    """Safe Streamlit callback navigating to canonical 5-workspace or legacy destinations."""
    clean_target = str(target_page or "Overview").strip()
    if clean_target in _PARENT_SLUGS:
        parent_page = clean_target
        if parent_page == "Calculation":
            child = target_module if target_module in CALCULATION_MODULES else "Unit Converter"
            st.session_state["calc_sub_module"] = child
        elif parent_page == "3D Simulation":
            child = target_module if target_module in SIMULATION_3D_MODULES else "Blast Furnace Studio"
            st.session_state["sim3d_sub_module"] = child
        else:
            child = None
    else:
        mapped = _ROUTE_ALIAS_MAP.get(clean_target.lower()) or ("Overview", None)
        parent_page, mapped_child = mapped
        child = target_module or mapped_child
        if parent_page == "Calculation":
            child = child if child in CALCULATION_MODULES else "Unit Converter"
            st.session_state["calc_sub_module"] = child
        elif parent_page == "3D Simulation":
            child = child if child in SIMULATION_3D_MODULES else "Blast Furnace Studio"
            st.session_state["sim3d_sub_module"] = child
        else:
            child = None

    st.session_state["main_navigation"] = parent_page
    _write_route_query_params(parent_page, child)


def _open_lab_view(view: str) -> None:
    st.session_state["_lab_entry"] = {
        "view": view,
        "query": st.session_state.get("ov_lab_search", "").strip() if view == "courses" else "",
    }
    navigate_to("Calculation", "ThermoForge Lab")


def _cb_mobile_subnav(parent_workspace: str, select_key: str) -> None:
    selected = str(st.session_state.get(select_key, "") or "")
    navigate_to(parent_workspace, selected)


def set_theme_mode(mode: str) -> None:
    """Switch workstation surface mode between charcoal dark and warm parchment light."""
    if mode in ("dark", "light"):
        st.session_state["tf_theme_mode"] = mode
        st.session_state["_tf_pending_theme_cookie"] = mode


def _get_safe_secrets():
    try:
        return st.secrets
    except Exception:
        return None


def _get_session_secret() -> bytes:
    return resolve_session_secret(secrets_obj=_get_safe_secrets())


def _try_restore_auth_from_cookie(auth_service: Any) -> dict[str, Any] | None:
    """Restore verified auth session across browser hard refresh without bypassing store checks."""
    if st.session_state.get("_tf_signed_out_explicitly"):
        return None
    raw_token = _safe_request_cookies().get("tf_auth_session")
    if not raw_token:
        return None
    payload = verify_session_token(raw_token, secret=_get_session_secret())
    if not payload:
        return None
    try:
        record = auth_service.store.get_by_email(payload["email"])
    except Exception:
        return None
    if not record:
        return None
    return {
        "user_id": record.get("id"),
        "email": str(record["email"]),
        "nickname": str(record["nickname"]),
        "backend": auth_service.backend_name,
        "created_at": str(record.get("created_at", "")),
    }


def _emit_pending_cookie_script() -> None:
    """Sync signed session and theme cookies into the browser once when state changes."""
    auth_action = st.session_state.pop("_tf_pending_auth_cookie", None)
    theme_cookie = st.session_state.pop("_tf_pending_theme_cookie", None)
    if not auth_action and not theme_cookie:
        return

    js_ops: list[str] = [
        'var isHttps = (window.location && window.location.protocol === "https:");',
        'var sameSiteAttr = isHttps ? "; SameSite=None; Secure" : "; SameSite=Lax";',
        "function writeCookie(name, val, maxAge) {",
        '  var c = name + "=" + encodeURIComponent(val) + "; path=/; max-age=" + maxAge + sameSiteAttr;',
        "  try { window.parent.document.cookie = c; } catch (e) {}",
        "  try { document.cookie = c; } catch (e) {}",
        "}",
    ]
    if isinstance(auth_action, tuple) and len(auth_action) == 2:
        mode, token = auth_action
        if mode == "set" and token:
            js_ops.append(f"writeCookie('tf_auth_session', {json.dumps(token)}, 604800);")
        elif mode == "clear":
            js_ops.append("writeCookie('tf_auth_session', '', 0);")
    if theme_cookie in ("dark", "light"):
        js_ops.append(f"writeCookie('tf_theme_mode', {json.dumps(theme_cookie)}, 2592000);")

    components.html(f"<script>(function(){{{' '.join(js_ops)}}})();</script>", height=0, width=0)


def _handle_authenticated_user(user: AuthUser, *, verified_signup: bool = False) -> None:
    """Open Overview after signup and preserve deep links for subsequent sign-ins."""
    st.session_state["_tf_signed_out_explicitly"] = False
    st.session_state["auth_user"] = {
        "user_id": user.user_id,
        "email": user.email,
        "nickname": user.nickname,
        "backend": user.backend,
        "created_at": user.created_at,
    }
    st.session_state["calc_history"] = []
    st.session_state["activity_log"] = []
    st.session_state["_last_tracked_page"] = None
    if isinstance(auth_service, CloudAuth):
        if auth_service.session:
            begin_session(auth_service)
    else:
        try:
            token = create_session_token(email=user.email, secret=_get_session_secret())
            st.session_state["_tf_pending_auth_cookie"] = ("set", token)
        except Exception:
            pass
    if verified_signup:
        navigate_to("Overview")
        return
    try:
        qp_page = str(st.query_params.get("page", "") or "").strip()
        qp_mod = str(st.query_params.get("module", "") or "").strip()
        qp_nav = str(st.query_params.get("nav", "") or "").strip()
    except Exception:
        qp_page = qp_mod = qp_nav = ""

    if qp_page or qp_mod or qp_nav:
        st.session_state.pop("_tf_last_qp_tuple", None)
        resolve_incoming_query_params()
    else:
        st.session_state["main_navigation"] = "Overview"


def sign_out_user() -> None:
    """Sign out the current member and return to the Auth Gate."""
    if isinstance(auth_service, CloudAuth):
        end_session(auth_service)
    st.session_state["auth_user"] = None
    st.session_state["_tf_signed_out_explicitly"] = True
    st.session_state["_tf_pending_auth_cookie"] = ("clear", "")
    st.session_state["calc_history"] = []
    st.session_state["activity_log"] = []
    st.session_state["_last_tracked_page"] = None
    st.session_state["main_navigation"] = "Overview"
    _write_route_query_params("Overview", None)


def render_footer(user_nickname: str | None = None) -> None:
    member_note = (
        f" &nbsp;|&nbsp; Signed in as <span class='tf-footer-strong'>{escape(user_nickname)}</span>"
        if user_nickname
        else ""
    )
    render_html(
        f"""
        <div class="tf-footer">
            <span>Built for Engineers, Designed for Discovery.</span>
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
def _load_visual_asset_uri(filename: str, revision: int = 0) -> str | None:
    """Load an asset as a data URI. Revision invalidates the Streamlit cache after a brand update."""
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
_brand_logo_path = _PAGE_ICON_PATH.with_name("thermoforge_logo.png")
_brand_logo_uri = _load_visual_asset_uri(
    _brand_logo_path.name,
    revision=_brand_logo_path.stat().st_mtime_ns if _brand_logo_path.is_file() else 0,
)
active_theme = st.session_state.get("tf_theme_mode", "dark")
resolve_incoming_query_params()
_current_parent = st.session_state.get("main_navigation", "Overview")
_current_sub = (
    st.session_state.get("calc_sub_module", "Unit Converter")
    if _current_parent == "Calculation"
    else (
        st.session_state.get("sim3d_sub_module", "Blast Furnace Studio")
        if _current_parent == "3D Simulation"
        else ""
    )
)
render_html(get_workstation_css(active_theme, logo_uri=_brand_logo_uri))

with st.container(key="tf_topbar_container"):
    st.markdown('<div class="tf-topbar-sentinel" style="display:none;"></div>', unsafe_allow_html=True)
    tb_left, tb_status, tb_toggle = st.columns([6.6, 1.35, 1.15])
    with tb_left:
        sub_html = f'<span class="tf-topbar-sub">· {escape(_current_sub)}</span>' if _current_sub else ""
        if _current_parent == "Overview":
            render_html(
                """
                <div class="tf-topbar-title">
                    <span class="tf-topbar-loc">Overview</span>
                </div>
                """
            )
        else:
            with st.container(key="tf_topbar_nav_group"):
                st.markdown('<div class="tf-topbar-nav-sentinel" style="display:none;"></div>', unsafe_allow_html=True)
                st.button(
                    "Overview",
                    key="topbar_overview_btn",
                    help="Return to Overview",
                    on_click=navigate_to,
                    args=("Overview",),
                )
                render_html(
                    f"""
                    <div class="tf-topbar-title">
                        <span class="tf-topbar-div">/</span>
                        <span class="tf-topbar-loc">{escape(_current_parent)}</span>
                        {sub_html}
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
_cloud = cloud_config(st.context.url)
if _cloud:
    from app.ui.cloud_session import begin_session, end_session, sync_session

    auth_service = CloudAuth(_cloud)
    if st.session_state.get("auth_user") and not st.session_state.get("_tf_access"):
        st.session_state["auth_user"] = None
    sync_session(auth_service, _handle_authenticated_user)
else:
    auth_service = build_auth_service(secrets=_get_safe_secrets())
auth_user = st.session_state.get("auth_user")
if not auth_user and not _cloud:
    restored = _try_restore_auth_from_cookie(auth_service)
    if restored:
        st.session_state["auth_user"] = restored
        auth_user = restored

if not auth_user:
    render_auth_gate(
        auth_service=auth_service,
        hero_uri=_load_visual_asset_uri("blast_furnace_hero.jpg"),
        logo_uri=_brand_logo_uri,
        on_authenticated=_handle_authenticated_user,
    )
    _emit_pending_cookie_script()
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
    with st.container(key="tf_sidebar_logo_wrap"):
        st.markdown('<div class="tf-brand-logo-sentinel" style="display:none;"></div>', unsafe_allow_html=True)
        st.button(
            "Overview",
            key="nav_overview",
            help="Return to Overview",
            on_click=navigate_to,
            args=("Overview",),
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
                route_name,
                key=widget_key,
                help=route_name,
                type="primary" if page == route_name else "secondary",
                on_click=navigate_to,
                args=(route_name,),
                width="stretch",
            )

    if st.session_state.get("_last_tracked_page") != page:
        st.session_state["_last_tracked_page"] = page
        record_activity(f"Opened {page}")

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


# ============================================================
# MOBILE SWIPE QUICK-NAVIGATION BAR
# ============================================================

with st.container(key="tf_mobile_nav_bar", horizontal=True, wrap=False):
    st.button(
        "Overview",
        key="mob_nav_overview",
        type="primary" if page == "Overview" else "secondary",
        on_click=navigate_to,
        args=("Overview",),
    )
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


def _render_workspace_subnav(
    parent_workspace: str,
    options: tuple[str, ...],
    active_module: str,
    prefix: str,
) -> None:
    """Render inline horizontal desktop module tabs and a mobile Module selectbox."""
    with st.container(key=f"tf_subnav_{prefix}_desktop"):
        cols = st.columns(len(options), gap="small")
        for col, mod_name in zip(cols, options):
            with col:
                st.button(
                    mod_name,
                    key=f"subnav_{prefix}_{_MODULE_SLUGS[mod_name]}",
                    type="primary" if active_module == mod_name else "secondary",
                    on_click=navigate_to,
                    args=(parent_workspace, mod_name),
                    width="stretch",
                )
    with st.container(key=f"tf_subnav_{prefix}_mobile"):
        sel_key = f"tf_mod_select_{prefix}"
        st.session_state[sel_key] = active_module
        st.selectbox(
            "Module",
            options=list(options),
            key=sel_key,
            on_change=_cb_mobile_subnav,
            args=(parent_workspace, sel_key),
        )


active_view = page
if page == "Calculation":
    _calc_mod = st.session_state.get("calc_sub_module", "Unit Converter")
    if _calc_mod not in CALCULATION_MODULES:
        _calc_mod = "Unit Converter"
    render_html('<h1 class="tf-title" style="margin: 0 0 0.35rem 0;">Calculation</h1>')
    _render_workspace_subnav("Calculation", CALCULATION_MODULES, _calc_mod, "calc")
    active_view = _calc_mod
elif page == "3D Simulation":
    _sim3d_mod = st.session_state.get("sim3d_sub_module", "Blast Furnace Studio")
    if _sim3d_mod not in SIMULATION_3D_MODULES:
        _sim3d_mod = "Blast Furnace Studio"
    render_html('<h1 class="tf-title" style="margin: 0 0 0.35rem 0;">3D Simulation</h1>')
    _render_workspace_subnav("3D Simulation", SIMULATION_3D_MODULES, _sim3d_mod, "sim3d")
    active_view = _sim3d_mod


# ============================================================
# PAGE 1: OVERVIEW
# ============================================================

if active_view == "Overview":

    furnace_hero_uri = _load_visual_asset_uri("thermoforge-overview-furnace.webp") or _load_visual_asset_uri("blast_furnace_hero.jpg")

    with st.container(key="tf_ov_hero"):
        st.markdown('<div class="tf-ov-hero-sentinel" style="display:none;"></div>', unsafe_allow_html=True)
        render_html(
            """
            <div class="tf-ov-hero-copy">
                <h1 class="tf-ov-hero-title">ThermoForge</h1>
                <p class="tf-ov-hero-lead">Run engineering calculations and explore blast furnace simulations.</p>
            </div>
            """
        )
        with st.container(key="tf_ov_hero_actions"):
            st.markdown('<div class="tf-ov-hero-actions-sentinel" style="display:none;"></div>', unsafe_allow_html=True)
            st.button(
                "Open Calculation",
                key="ov_open_calc_btn",
                type="primary",
                on_click=navigate_to,
                args=("Calculation", "Unit Converter"),
            )
            st.button(
                "Open 3D Simulation →",
                key="ov_open_sim3d_btn",
                on_click=navigate_to,
                args=("3D Simulation", "Blast Furnace Studio"),
            )
        if furnace_hero_uri:
            render_html(
                f"""
                <div class="tf-ov-hero-photo">
                    <img src="{furnace_hero_uri}" alt="" width="2001" height="786" />
                </div>
                """
            )

    with st.container(key="tf_lab_entry", border=True):
        with st.container(horizontal=True, vertical_alignment="center"):
            render_html(
                f'<div class="tf-lab-heading"><img src="{_brand_logo_uri}" alt="" width="36" height="36">'
                '<span>ThermoForge Lab</span></div>'
            )
            st.button(
                "Open Lab →", key="ov_open_lab_btn",
                on_click=_open_lab_view, args=("home",),
            )
        # In bare imports Streamlit reuses the root delta generator for
        # forms, leaking their ID to subsequent widgets in the same process.
        if st.runtime.exists():
            with st.form("ov_lab_courses", border=False):
                with st.container(horizontal=True, vertical_alignment="bottom"):
                    st.text_input(
                        "Cari mata kuliah", key="ov_lab_search", max_chars=100,
                        placeholder="Bioflotasi, pelat kapal, baterai, MG4025…",
                        label_visibility="collapsed",
                    )
                    st.form_submit_button(
                        "Cari mata kuliah", key="ov_course_btn", type="primary",
                        on_click=_open_lab_view, args=("courses",),
                    )
                    st.form_submit_button(
                        "Lanjutkan proyek", key="ov_resume_btn",
                        on_click=_open_lab_view, args=("projects",),
                    )

    ov_links = [
        (
            "Calculation",
            "Convert units, solve gas and heat problems, and visualize results.",
            "Calculation",
            "Unit Converter",
            "ov_link_calc",
        ),
        (
            "3D Simulation",
            "Open the blast furnace studio and explore the 3D model.",
            "3D Simulation",
            "Blast Furnace Studio",
            "ov_link_sim3d",
        ),
        (
            "Scientific Reference",
            "Browse the sources behind the engineering modules.",
            "Scientific Reference",
            None,
            "ov_link_ref",
        ),
        (
            "Founder",
            "Meet the creator of the platform.",
            "Founder",
            None,
            "ov_link_founder",
        ),
    ]

    for row_pair in (ov_links[:2], ov_links[2:]):
        lcol, rcol = st.columns(2, gap="medium")
        for col, (l_title, l_desc, target_parent, target_child, btn_key) in zip((lcol, rcol), row_pair):
            with col:
                with st.container(key=f"tf_ov_link_row_{btn_key}"):
                    st.markdown('<div class="tf-ov-link-sentinel" style="display:none;"></div>', unsafe_allow_html=True)
                    render_html(
                        f"""
                        <div class="tf-ov-link-copy">
                            <div class="tf-ov-link-title">{escape(l_title)}</div>
                            <div class="tf-ov-link-desc">{escape(l_desc)}</div>
                        </div>
                        """
                    )
                    st.button(
                        "→",
                        key=btn_key,
                        help=f"Open {l_title}",
                        on_click=navigate_to,
                        args=(target_parent, target_child),
                    )


# ============================================================
# PAGE 2: UNIT CONVERTER
# ============================================================

elif active_view == "Unit Converter":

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
                    <td class="tf-num">{conv_val:.8g}</td>
                    <td class="tf-num">{conv_val:.3e}</td>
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
                        <th class="tf-num">Decimal Value</th>
                        <th class="tf-num">Scientific</th>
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

elif active_view == "Ideal Gas Law":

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

elif active_view == "Sensible Heat":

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
                "Model TF-M02 assumes constant cₚ and single-phase behavior. For temperature-dependent reaction enthalpy, use 3D Simulation → Blast Furnace Studio."
            )
        except (SensibleHeatError, TypeError, ValueError) as exc:
            st.error(f"Calculation error: {exc}")


# ============================================================
# PAGE 5: SIMULATION LAB
# ============================================================

elif active_view == "Simulation Lab":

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


elif active_view == "ThermoForge Lab":
    from app.studios.lab import render_lab

    render_lab(
        email=_auth_email, theme=active_theme,
        entry=st.session_state.pop("_lab_entry", None),
        cloud={**_cloud, "user_id": _auth_info["user_id"]} if _cloud else None,
    )

elif active_view == "Engineering Visualizer":

    render_pv_visualizer_page(page_header, log_calculation, theme_mode=active_theme)


elif active_view == "Blast Furnace Studio":

    render_blast_furnace_studio_page(page_header, log_calculation, theme_mode=active_theme)


elif active_view == "Blast Furnace 3D":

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


elif active_view == "Founder":

    render_founder_page(page_header)


# ============================================================
# PAGE 9: SCIENTIFIC REFERENCE
# ============================================================

elif active_view == "Scientific Reference":

    page_header(
        "System Reference & Traceability",
        "Scientific Reference",
        "Governing equations, explicit assumptions, unit standards, NIST-JANAF provenance, and known model boundaries.",
        badge="THERMOFORGE REFERENCE",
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

_emit_pending_cookie_script()
render_footer(_auth_nickname)

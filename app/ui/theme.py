"""STIX Two Text + Source Sans 3 Editorial Engineering design system for ThermoForge."""

from __future__ import annotations

from typing import Any

THERMOFORGE_SERIF_STACK = '"STIX Two Text", "Georgia", serif'
THERMOFORGE_SANS_STACK = '"Source Sans 3", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
THERMOFORGE_MONO_STACK = '"JetBrains Mono", "IBM Plex Mono", "Consolas", monospace'

THERMOFORGE_PALETTE = {
    "bg": "#151413",
    "sidebar": "#131211",
    "panel": "#1D1B18",
    "panel_alt": "#24211D",
    "panel_muted": "#181614",
    "border": "#2E2924",
    "text": "#EFEAE2",
    "text_soft": "#CBC3B7",
    "muted": "#938B80",
    "copper": "#B4835A",
    "copper_bright": "#C99A70",
    "amber": "#AA8154",
    "slate": "#7D8B97",
    "sage": "#6F8E72",
    "rust": "#A85D4E",
}

THERMOFORGE_LIGHT_PALETTE = {
    "bg": "#F2ECE3",
    "sidebar": "#EAE1D5",
    "panel": "#FAF6F0",
    "panel_alt": "#F1E9DE",
    "panel_muted": "#EFE7DC",
    "border": "#D9CEBF",
    "text": "#231F1B",
    "text_soft": "#4A433B",
    "muted": "#746A5F",
    "copper": "#92623D",
    "copper_bright": "#7A4F2F",
    "amber": "#8A623C",
    "slate": "#536574",
    "sage": "#516F54",
    "rust": "#984E41",
}


def get_active_palette(theme_mode: str = "dark") -> dict[str, str]:
    """Return palette dictionary for the active surface mode."""
    if theme_mode == "light":
        return THERMOFORGE_LIGHT_PALETTE
    return THERMOFORGE_PALETTE


def _svg_data_uri(svg_markup: str) -> str:
    """Encode clean SVG path markup into a compact data URI for CSS mask icons."""
    compact = (
        svg_markup.strip()
        .replace("#", "%23")
        .replace("<", "%3C")
        .replace(">", "%3E")
        .replace('"', "'")
    )
    return f"data:image/svg+xml,{compact}"


_NAV_ICON_SVGS = [
    # 1: Calculation
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7h8m4 0h4"/><circle cx="14" cy="7" r="2"/><path d="M4 17h4m4 0h8"/><circle cx="10" cy="17" r="2"/><path d="M4 12h16"/></svg>',
    # 2: 3D Simulation
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2.5 20 7v10l-8 4.5L4 17V7z"/><path d="M12 11.5 20 7"/><path d="M12 11.5v10"/><path d="M12 11.5 4 7"/></svg>',
    # 3: Scientific Reference
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><path d="M7 3h8l4 4v14H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/><path d="M14 3v5h5"/><path d="M9 13h6m-6 4h4"/></svg>',
    # 4: Founder
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M5 20c0-3.5 3.1-5.5 7-5.5s7 2 7 5.5"/></svg>',
]


NAV_ROUTE_KEYS = [
    ("Calculation", "nav_calculation"),
    ("3D Simulation", "nav_simulation_3d"),
    ("Scientific Reference", "nav_documentation"),
    ("Founder", "nav_founder"),
]

NAV_MOBILE_LABELS = {
    "Overview": "Overview",
    "Calculation": "Calculation",
    "3D Simulation": "3D Simulation",
    "Scientific Reference": "Scientific Reference",
    "Founder": "Founder",
}


def _build_nav_icon_css() -> str:
    rules: list[str] = []
    for (_, widget_key), svg in zip(NAV_ROUTE_KEYS, _NAV_ICON_SVGS):
        uri = _svg_data_uri(svg)
        rules.append(
            f"""
            .stApp .st-key-{widget_key} button::before {{
                -webkit-mask-image: url("{uri}");
                mask-image: url("{uri}");
            }}
            """
        )
    return "\n".join(rules)


def apply_editorial_plotly_layout(
    fig: Any,
    *,
    title: str | None = None,
    xaxis_title: str | None = None,
    yaxis_title: str | None = None,
    height: int | None = None,
    margin: dict[str, int] | None = None,
    legend_bottom: bool = False,
    theme_mode: str = "dark",
) -> Any:
    """Apply consistent matte charcoal and warm bronze EB Garamond styling to a Plotly figure."""
    pal = get_active_palette(theme_mode)
    is_light = theme_mode == "light"
    plot_bg = "#F4EEE5" if is_light else "#161513"
    grid_rgba = "rgba(116, 106, 95, 0.16)" if is_light else "rgba(196, 154, 114, 0.12)"
    line_rgba = "rgba(116, 106, 95, 0.28)" if is_light else "rgba(196, 154, 114, 0.24)"

    layout_kwargs: dict[str, Any] = {
        "autosize": True,
        "template": "plotly_white" if is_light else "plotly_dark",
        "paper_bgcolor": pal["panel"],
        "plot_bgcolor": plot_bg,
        "font": {
            "family": THERMOFORGE_SERIF_STACK,
            "color": pal["text"],
            "size": 14,
        },
        "hoverlabel": {
            "bgcolor": pal["panel_alt"],
            "bordercolor": pal["copper"],
            "font": {
                "family": THERMOFORGE_MONO_STACK,
                "size": 12,
                "color": pal["text"],
            },
        },
    }
    if title is not None:
        layout_kwargs["title"] = {
            "text": title,
            "font": {
                "family": THERMOFORGE_SERIF_STACK,
                "size": 17,
                "color": pal["text"],
            },
            "x": 0.0,
            "y": 0.96,
            "automargin": True,
        }
    if xaxis_title is not None:
        layout_kwargs["xaxis_title"] = xaxis_title
    if yaxis_title is not None:
        layout_kwargs["yaxis_title"] = yaxis_title
    if height is not None:
        layout_kwargs["height"] = height
    if margin is not None:
        layout_kwargs["margin"] = margin
    if legend_bottom:
        layout_kwargs["legend"] = {
            "orientation": "h",
            "yanchor": "top",
            "y": -0.22,
            "xanchor": "left",
            "x": 0,
            "font": {"family": THERMOFORGE_SERIF_STACK, "size": 12.5, "color": pal["text_soft"]},
        }
    else:
        layout_kwargs["legend"] = {
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "left",
            "x": 0,
            "font": {"family": THERMOFORGE_SERIF_STACK, "size": 12.5, "color": pal["text_soft"]},
        }

    fig.update_layout(**layout_kwargs)
    axis_style = {
        "automargin": True,
        "showgrid": True,
        "gridcolor": grid_rgba,
        "linecolor": line_rgba,
        "zerolinecolor": "rgba(180, 131, 90, 0.28)",
        "tickfont": {
            "family": THERMOFORGE_MONO_STACK,
            "size": 11,
            "color": pal["text_soft"],
        },
        "title_font": {
            "family": THERMOFORGE_SERIF_STACK,
            "size": 14,
            "color": pal["text"],
        },
    }
    fig.update_xaxes(**axis_style)
    fig.update_yaxes(**axis_style)
    return fig


def get_workstation_css(theme_mode: str = "dark", logo_uri: str | None = None) -> str:
    """Return cohesive STIX Two Text + Source Sans 3 CSS stylesheet for the active surface mode."""
    pal = get_active_palette(theme_mode)
    is_light = theme_mode == "light"
    border_subtle = "rgba(74, 67, 59, 0.14)" if is_light else "rgba(255, 255, 255, 0.068)"
    border_warm = "rgba(146, 98, 61, 0.28)" if is_light else "rgba(196, 154, 114, 0.18)"
    shadow_card = (
        "0 6px 18px rgba(42, 34, 26, 0.06)"
        if is_light
        else "0 8px 22px rgba(6, 5, 4, 0.28)"
    )
    ambient_wash = (
        "radial-gradient(ellipse at 72% 4%, rgba(146, 98, 61, 0.055) 0%, transparent 56%)"
        if is_light
        else "radial-gradient(ellipse at 72% 4%, rgba(180, 131, 90, 0.045) 0%, transparent 56%)"
    )
    nav_active_bg = (
        "linear-gradient(90deg, rgba(146, 98, 61, 0.16) 0%, rgba(146, 98, 61, 0.04) 76%, transparent 100%)"
        if is_light
        else "linear-gradient(90deg, rgba(180, 131, 90, 0.19) 0%, rgba(180, 131, 90, 0.04) 76%, transparent 100%)"
    )
    nav_hover_bg = "rgba(146, 98, 61, 0.08)" if is_light else "rgba(180, 131, 90, 0.08)"
    input_bg = "#FFFFFF" if is_light else "#161412"
    input_border = "#CFC3B4" if is_light else "#302A24"
    table_head_bg = "#EAE1D5" if is_light else "#211E1B"
    table_even_bg = "rgba(234, 225, 213, 0.42)" if is_light else "rgba(22, 20, 18, 0.55)"
    btn_bg = "#EFE7DC" if is_light else "#211E1B"
    btn_hover_bg = "#E5DACB" if is_light else "#2A2622"
    btn_border = "#CBBBA7" if is_light else "#3A332C"
    btn_text = "#231F1B" if is_light else "#EFEAE2"
    circle_bg = "rgba(146, 98, 61, 0.09)" if is_light else "rgba(180, 131, 90, 0.09)"
    circle_hover_bg = "rgba(146, 98, 61, 0.20)" if is_light else "rgba(180, 131, 90, 0.22)"
    primary_bg = "rgba(146, 98, 61, 0.90)" if is_light else "rgba(146, 102, 65, 0.85)"
    primary_hover_bg = "rgba(130, 84, 50, 0.96)" if is_light else "rgba(168, 118, 76, 0.94)"
    primary_border = "rgba(146, 98, 61, 0.65)" if is_light else "rgba(204, 160, 119, 0.52)"
    nav_icon_css = _build_nav_icon_css()
    logo_bg_css = (
        f'background: #151413 url("{logo_uri}") center/88% no-repeat !important;'
        if logo_uri
        else "background: #151413 !important;"
    )

    return f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&family=Source+Sans+3:ital,wght@0,400;0,600;1,400&family=STIX+Two+Text:wght@600&display=swap');

    :root {{
        --tf-bg: {pal["bg"]};
        --tf-sidebar: {pal["sidebar"]};
        --tf-panel: {pal["panel"]};
        --tf-panel-alt: {pal["panel_alt"]};
        --tf-panel-muted: {pal["panel_muted"]};
        --tf-border: {pal["border"]};
        --tf-border-subtle: {border_subtle};
        --tf-border-warm: {border_warm};
        --tf-border-hover: {pal["copper_bright"]};
        --tf-text: {pal["text"]};
        --tf-text-soft: {pal["text_soft"]};
        --tf-muted: {pal["muted"]};
        --tf-accent: {pal["copper"]};
        --tf-accent-bright: {pal["copper_bright"]};
        --tf-amber: {pal["amber"]};
        --tf-cobalt: {pal["slate"]};
        --tf-green: {pal["sage"]};
        --tf-rust: {pal["rust"]};
        --tf-shadow-card: {shadow_card};
        --tf-font-serif: "STIX Two Text", "Georgia", serif;
        --tf-font-sans: "Source Sans 3", system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        --tf-font-mono: "JetBrains Mono", "IBM Plex Mono", "Consolas", monospace;
    }}

    @keyframes tfPageEnter {{
        from {{ opacity: 0; transform: translateY(5px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}

    @keyframes tfResultReveal {{
        from {{ opacity: 0; transform: translateY(4px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}

    @keyframes tfPulseSage {{
        0%, 100% {{ opacity: 0.78; transform: scale(1); }}
        50% {{ opacity: 1; transform: scale(1.08); }}
    }}

    html, body, .stApp,
    [data-testid="stMarkdownContainer"],
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stWidgetLabel"],
    [data-testid="stCaptionContainer"],
    div[data-baseweb="select"] span,
    input, textarea, select, button,
    .stButton button, .stDownloadButton > button,
    .tf-subtitle, .tf-card h3,
    .tf-eyebrow, .tf-badge, .tf-card-tag, .tf-table th {{
        font-family: var(--tf-font-sans) !important;
        color: var(--tf-text);
    }}

    /* Headings use STIX Two Text 600 */
    h1, h2, .tf-title, .tf-ov-hero-title, .tf-section-bar, .tf-hero-title {{
        font-family: var(--tf-font-serif) !important;
        font-weight: 600 !important;
        color: var(--tf-text);
    }}

    h1, .tf-title {{
        font-size: clamp(1.75rem, 2.3vw, 2.25rem) !important;
        line-height: 1.15 !important;
    }}

    .tf-section-bar {{
        font-size: clamp(1.18rem, 1.5vw, 1.45rem) !important;
        line-height: 1.2 !important;
    }}

    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] label,
    .tf-table th {{
        font-size: 0.875rem !important;
        line-height: 1.4 !important;
    }}

    /* Preserve math rendering internal typography (KaTeX & custom SVG fractions) */
    .katex, .katex * {{
        font-family: KaTeX_Main, "Times New Roman", serif !important;
    }}

    /* Tabular numerals & aligned numeric columns */
    table, .tf-table, .tf-table td, .tf-table th,
    [data-testid="stDataFrame"], [data-testid="stMetricValue"],
    .tf-bench-v, .tf-hist-val, div[data-baseweb="input"] input {{
        font-family: var(--tf-font-sans) !important;
        font-variant-numeric: tabular-nums !important;
    }}

    [data-testid="stMetricValue"] {{
        font-weight: 600 !important;
        font-size: clamp(1.05rem, 1.3vw, 1.25rem) !important;
        line-height: 1.35 !important;
    }}

    /* Visible keyboard focus ring for navigation & interactive controls */
    .stApp button:focus-visible,
    .stApp a:focus-visible,
    .stApp [role="tab"]:focus-visible {{
        outline: 2px solid var(--tf-accent-bright) !important;
        outline-offset: 2px !important;
    }}

    .stApp {{
        background-color: var(--tf-bg) !important;
        background-image: {ambient_wash} !important;
    }}

    [data-testid="stAppViewContainer"] {{
        background: transparent;
        display: flex !important;
        width: 100% !important;
        overflow-x: clip !important;
    }}

    [data-testid="stAppViewContainer"] > div:not([data-testid="stSidebar"]),
    [data-testid="stMain"] {{
        flex: 1 1 auto !important;
        min-width: 0 !important;
        width: 100% !important;
        max-width: 100% !important;
        transition:
            width 340ms cubic-bezier(0.22, 1, 0.36, 1),
            max-width 340ms cubic-bezier(0.22, 1, 0.36, 1),
            flex-basis 340ms cubic-bezier(0.22, 1, 0.36, 1) !important;
    }}

    .block-container,
    [data-testid="stMainBlockContainer"] {{
        max-width: 1440px !important;
        width: 100% !important;
        padding-top: 2.35rem !important;
        padding-bottom: 2.2rem !important;
        transition:
            max-width 340ms cubic-bezier(0.22, 1, 0.36, 1),
            padding 340ms cubic-bezier(0.22, 1, 0.36, 1) !important;
    }}

    .stApp:has([data-testid="stSidebar"][data-collapsed="true"]) .block-container,
    .stApp:has([data-testid="stSidebar"][data-collapsed="true"]) [data-testid="stMainBlockContainer"],
    .stApp:has([data-testid="stSidebar"][aria-expanded="false"]) .block-container,
    .stApp:has([data-testid="stSidebar"][aria-expanded="false"]) [data-testid="stMainBlockContainer"] {{
        max-width: 100% !important;
        width: 100% !important;
    }}

    @media (min-width: 961px) {{
        .stApp:has([data-testid="stSidebar"][data-collapsed="false"]) .block-container,
        .stApp:has([data-testid="stSidebar"][data-collapsed="false"]) [data-testid="stMainBlockContainer"],
        .stApp:has([data-testid="stSidebar"][aria-expanded="true"]) .block-container,
        .stApp:has([data-testid="stSidebar"][aria-expanded="true"]) [data-testid="stMainBlockContainer"] {{
            padding-left: 3.1rem !important;
            padding-right: 3.1rem !important;
        }}

        .stApp:has([data-testid="stSidebar"][data-collapsed="true"]) .block-container,
        .stApp:has([data-testid="stSidebar"][data-collapsed="true"]) [data-testid="stMainBlockContainer"],
        .stApp:has([data-testid="stSidebar"][aria-expanded="false"]) .block-container,
        .stApp:has([data-testid="stSidebar"][aria-expanded="false"]) [data-testid="stMainBlockContainer"] {{
            padding-left: 3.75rem !important;
            padding-right: 3.75rem !important;
        }}
    }}

    .tf-title, .tf-card h3, .tf-brand-title, h1, h2, h3 {{
        letter-spacing: -0.012em;
    }}

    p, li {{
        font-size: 1.04rem;
        line-height: 1.54;
    }}

    [data-testid="stCaptionContainer"] p {{
        font-size: 0.92rem !important;
        color: var(--tf-muted) !important;
    }}

    /* Monospace strictly reserved for metrics, equations, inputs, and ledger readouts */
    .tf-topbar-val,
    .tf-hist-val,
    .tf-bench-v,
    [data-testid="stMetricValue"],
    div[data-baseweb="input"] input,
    .tf-mono,
    code, pre {{
        font-family: var(--tf-font-mono) !important;
        font-variant-numeric: tabular-nums;
    }}

    /* Sidebar with Smooth Collapse & Zero Empty Residual Void */
    [data-testid="stSidebar"] {{
        background: var(--tf-sidebar) !important;
        border-right: 1px solid var(--tf-border-subtle);
        overflow: hidden !important;
        transition:
            width 340ms cubic-bezier(0.22, 1, 0.36, 1),
            min-width 340ms cubic-bezier(0.22, 1, 0.36, 1),
            max-width 340ms cubic-bezier(0.22, 1, 0.36, 1),
            flex-basis 340ms cubic-bezier(0.22, 1, 0.36, 1),
            margin 340ms cubic-bezier(0.22, 1, 0.36, 1),
            padding 340ms cubic-bezier(0.22, 1, 0.36, 1),
            transform 340ms cubic-bezier(0.22, 1, 0.36, 1),
            border-color 240ms ease,
            opacity 240ms ease !important;
    }}

    [data-testid="stSidebar"][data-collapsed="false"],
    [data-testid="stSidebar"][aria-expanded="true"] {{
        width: 248px !important;
        min-width: 248px !important;
        max-width: 248px !important;
        flex: 0 0 248px !important;
        transform: translateX(0) !important;
        opacity: 1 !important;
    }}

    [data-testid="stSidebar"][data-collapsed="true"],
    [data-testid="stSidebar"][aria-expanded="false"] {{
        width: 0 !important;
        min-width: 0 !important;
        max-width: 0 !important;
        flex: 0 0 0px !important;
        margin: 0 !important;
        padding: 0 !important;
        border-right-width: 0 !important;
        border-right-color: transparent !important;
        transform: translateX(-100%) !important;
        pointer-events: none !important;
        opacity: 0 !important;
    }}

    [data-testid="stSidebar"][data-collapsed="true"] [data-testid="stSidebarResizeHandle"],
    [data-testid="stSidebar"][aria-expanded="false"] [data-testid="stSidebarResizeHandle"] {{
        display: none !important;
    }}

    [data-testid="stSidebar"] > div:first-child {{
        background: transparent;
        padding-top: 1.1rem !important;
        min-width: min(248px, 84vw);
        transition: opacity 200ms ease !important;
    }}

    [data-testid="stSidebar"][data-collapsed="true"] > div:first-child,
    [data-testid="stSidebar"][aria-expanded="false"] > div:first-child {{
        opacity: 0 !important;
    }}

    /* Brand Header in Sidebar (standalone clickable logo emblem only) */
    .stApp .st-key-tf_sidebar_logo_wrap,
    .stApp [data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(> .element-container .tf-brand-logo-sentinel),
    .stApp [data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-brand-logo-sentinel) {{
        display: flex !important;
        flex-direction: row !important;
        align-items: center !important;
        padding: 0.25rem 0.25rem 0.85rem !important;
        margin-bottom: 0.7rem !important;
        border-bottom: 1px solid var(--tf-border-subtle) !important;
    }}

    .stApp [data-testid="stSidebar"] [data-testid="stElementContainer"]:has(.tf-brand-logo-sentinel),
    .stApp [data-testid="stSidebar"] .element-container:has(.tf-brand-logo-sentinel) {{
        display: none !important;
    }}

    .stApp .st-key-nav_overview .stButton,
    .stApp .st-key-tf_sidebar_logo_wrap > [data-testid="stElementContainer"] .stButton,
    .stApp .st-key-tf_sidebar_logo_wrap > .element-container .stButton,
    .stApp [data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(> .element-container .tf-brand-logo-sentinel) > .element-container .stButton,
    .stApp [data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-brand-logo-sentinel) > [data-testid="stElementContainer"] .stButton {{
        width: auto !important;
        flex: 0 0 auto !important;
    }}

    .stApp .st-key-nav_overview .stButton button,
    .stApp .st-key-nav_overview .stButton button[data-testid],
    .stApp .st-key-tf_sidebar_logo_wrap > [data-testid="stElementContainer"] .stButton button,
    .stApp .st-key-tf_sidebar_logo_wrap > .element-container .stButton button,
    .stApp [data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(> .element-container .tf-brand-logo-sentinel) > .element-container .stButton button,
    .stApp [data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-brand-logo-sentinel) > [data-testid="stElementContainer"] .stButton button {{
        width: 42px !important;
        min-width: 42px !important;
        height: 42px !important;
        min-height: 42px !important;
        padding: 0 !important;
        border-radius: 8px !important;
        {logo_bg_css}
        border: 1px solid var(--tf-border-warm) !important;
        box-shadow: 0 4px 12px rgba(6, 5, 4, 0.24) !important;
        position: relative !important;
        overflow: hidden !important;
    }}

    .stApp .st-key-nav_overview .stButton button:hover,
    .stApp .st-key-tf_sidebar_logo_wrap > [data-testid="stElementContainer"] .stButton button:hover,
    .stApp .st-key-tf_sidebar_logo_wrap > .element-container .stButton button:hover,
    .stApp [data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(> .element-container .tf-brand-logo-sentinel) > .element-container .stButton button:hover,
    .stApp [data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-brand-logo-sentinel) > [data-testid="stElementContainer"] .stButton button:hover {{
        border-color: var(--tf-accent-bright) !important;
        transform: translateY(-1px);
    }}

    .stApp .st-key-nav_overview .stButton button p,
    .stApp .st-key-nav_overview .stButton button span,
    .stApp .st-key-tf_sidebar_logo_wrap > [data-testid="stElementContainer"] .stButton button p,
    .stApp .st-key-tf_sidebar_logo_wrap > .element-container .stButton button p,
    .stApp [data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(> .element-container .tf-brand-logo-sentinel) > .element-container .stButton button p,
    .stApp [data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-brand-logo-sentinel) > [data-testid="stElementContainer"] .stButton button p {{
        font-size: 0 !important;
        line-height: 0 !important;
        color: transparent !important;
        -webkit-text-fill-color: transparent !important;
        opacity: 0 !important;
        width: 0 !important;
        height: 0 !important;
        overflow: hidden !important;
        position: absolute !important;
    }}

    .tf-brand-box {{
        display: flex;
        align-items: center;
        padding: 0.25rem 0.25rem 0.85rem;
        margin-bottom: 0.7rem;
        border-bottom: 1px solid var(--tf-border-subtle);
    }}

    .tf-brand-row {{
        display: flex;
        align-items: center;
        gap: 0.78rem;
    }}

    .tf-brand-mark {{
        width: 40px;
        height: 40px;
        flex-shrink: 0;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        overflow: hidden;
        padding: 0;
        border-radius: 8px;
        background: #151413;
        border: 1px solid var(--tf-border-warm);
        box-shadow: 0 4px 12px rgba(6, 5, 4, 0.24);
    }}

    .tf-brand-logo-img {{
        width: 100%;
        height: 100%;
        display: block;
        object-fit: cover;
        border-radius: 7px;
    }}

    .tf-brand-title {{
        color: var(--tf-text);
        font-size: 1.58rem;
        font-weight: 600;
        line-height: 1.04;
    }}

    .tf-brand-sub {{
        margin-top: 0.14rem;
        color: var(--tf-muted);
        font-family: var(--tf-font-serif) !important;
        font-size: 0.86rem;
        letter-spacing: 0.04em;
    }}

    /* Sidebar Nav Items (Semantic st-key Buttons with Crisp Outline SVG Icons) */
    .stApp .st-key-tf_sidebar_nav {{
        gap: 0.14rem !important;
    }}

    .stApp .st-key-tf_sidebar_nav [data-testid="stVerticalBlock"] {{
        gap: 0.14rem !important;
    }}

    /* Sidebar Nav Items (Source Sans 3 600, 15-16px) */
    .stApp .st-key-tf_sidebar_nav .stButton button,
    .stApp .st-key-tf_sidebar_nav .stButton button[data-testid="stBaseButton-secondary"],
    .stApp .st-key-tf_sidebar_nav .stButton button[data-testid="stBaseButton-primary"] {{
        display: flex !important;
        justify-content: flex-start !important;
        align-items: center !important;
        gap: 0.72rem !important;
        width: 100% !important;
        min-height: 2.25rem !important;
        height: 2.25rem !important;
        margin: 0 !important;
        padding: 0.35rem 0.76rem !important;
        border: none !important;
        border-radius: 0 6px 6px 0 !important;
        background: transparent !important;
        font-family: var(--tf-font-sans) !important;
        font-size: 0.98rem !important;
        font-weight: 600 !important;
        line-height: 1.35 !important;
        color: var(--tf-text-soft) !important;
        box-shadow: none !important;
        transition: background-color 150ms ease, color 150ms ease, box-shadow 150ms ease;
    }}

    .stApp .st-key-tf_sidebar_nav .stButton button p,
    .stApp .st-key-tf_sidebar_nav .stButton button span {{
        font-family: var(--tf-font-sans) !important;
        color: var(--tf-text-soft) !important;
        -webkit-text-fill-color: var(--tf-text-soft) !important;
        font-size: 0.98rem !important;
        font-weight: 600 !important;
    }}

    .stApp .st-key-tf_sidebar_nav .stButton button::before {{
        content: "" !important;
        display: inline-block !important;
        width: 17px !important;
        height: 17px !important;
        flex-shrink: 0 !important;
        background-color: var(--tf-muted) !important;
        -webkit-mask-repeat: no-repeat !important;
        mask-repeat: no-repeat !important;
        -webkit-mask-size: contain !important;
        mask-size: contain !important;
        -webkit-mask-position: center !important;
        mask-position: center !important;
        transition: background-color 150ms ease;
    }}

    {nav_icon_css}

    .stApp .st-key-tf_sidebar_nav .stButton button:hover {{
        background: {nav_hover_bg} !important;
        color: var(--tf-text) !important;
    }}

    .stApp .st-key-tf_sidebar_nav .stButton button:hover p {{
        color: var(--tf-text) !important;
        -webkit-text-fill-color: var(--tf-text) !important;
    }}

    .stApp .st-key-tf_sidebar_nav .stButton button:hover::before {{
        background-color: var(--tf-accent-bright) !important;
    }}

    .stApp .st-key-tf_sidebar_nav .stButton button[kind="primary"],
    .stApp .st-key-tf_sidebar_nav .stButton button[data-testid="stBaseButton-primary"],
    .stApp .st-key-tf_sidebar_nav .stButton button[kind="primary"]:hover,
    .stApp .st-key-tf_sidebar_nav .stButton button[data-testid="stBaseButton-primary"]:hover {{
        background: {nav_active_bg} !important;
        box-shadow: inset 3px 0 0 var(--tf-accent-bright) !important;
        color: var(--tf-text) !important;
        font-weight: 600 !important;
    }}

    .stApp .st-key-tf_sidebar_nav .stButton button[kind="primary"] p,
    .stApp .st-key-tf_sidebar_nav .stButton button[data-testid="stBaseButton-primary"] p {{
        color: var(--tf-text) !important;
        -webkit-text-fill-color: var(--tf-text) !important;
        font-weight: 600 !important;
    }}

    .stApp .st-key-tf_sidebar_nav .stButton button[kind="primary"]::before,
    .stApp .st-key-tf_sidebar_nav .stButton button[data-testid="stBaseButton-primary"]::before {{
        background-color: var(--tf-accent-bright) !important;
    }}

    .stApp .st-key-tf_sidebar_nav [data-testid="stTooltipHoverTarget"] {{
        width: 100% !important;
        display: block !important;
    }}

    /* Replace default Streamlit red horizontal radio circle accents on main content with warm bronze */
    .stApp [data-testid="stRadio"] [data-baseweb="radio"] div:has(> input:checked),
    .stApp [data-testid="stCheckbox"] [data-baseweb="checkbox"] span:has(> input:checked) {{
        border-color: var(--tf-accent) !important;
    }}

    /* Subtle Orbital Dusk Crest at Sidebar Base */
    .tf-sidebar-crest {{
        margin-top: 1.1rem;
        padding: 1.2rem 0.65rem 0.95rem;
        border-top: 1px solid var(--tf-border-subtle);
        border-radius: 6px;
        background:
            radial-gradient(ellipse at 50% 96%, rgba(180, 131, 90, 0.14) 0%, transparent 65%),
            linear-gradient(180deg, transparent 0%, rgba(180, 131, 90, 0.04) 100%);
        text-align: center;
    }}

    .tf-sidebar-crest-tag {{
        margin-top: 0.42rem;
        font-family: var(--tf-font-serif) !important;
        font-style: italic;
        font-size: 0.94rem;
        line-height: 1.28;
        color: var(--tf-text-soft);
    }}

    /* Top Workstation Bar */
    [data-testid="stVerticalBlock"]:has(> .element-container .tf-topbar-sentinel),
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-topbar-sentinel) {{
        padding-bottom: 0.62rem;
        margin-bottom: 1.15rem;
        border-bottom: 1px solid var(--tf-border-subtle);
        gap: 0 !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-topbar-sentinel) > [data-testid="stHorizontalBlock"],
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-topbar-sentinel) > [data-testid="stHorizontalBlock"] {{
        align-items: center !important;
    }}

    .tf-topbar-crumb-row {{
        display: flex;
        align-items: center;
        flex-wrap: nowrap;
        gap: 0.35rem;
        min-height: 1.8rem;
    }}

    .stApp .st-key-tf_topbar_nav_group,
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-topbar-nav-sentinel),
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-topbar-nav-sentinel) {{
        display: flex !important;
        flex-direction: row !important;
        align-items: center !important;
        flex-wrap: wrap !important;
        gap: 0.38rem !important;
    }}

    .stApp [data-testid="stElementContainer"]:has(.tf-topbar-nav-sentinel),
    .stApp .element-container:has(.tf-topbar-nav-sentinel) {{
        display: none !important;
    }}

    .stApp .st-key-tf_topbar_nav_group > [data-testid="stElementContainer"],
    .stApp .st-key-tf_topbar_nav_group > .element-container,
    .stApp .st-key-tf_topbar_nav_group .stButton {{
        width: auto !important;
        flex: 0 0 auto !important;
    }}

    .stApp .st-key-topbar_overview_btn .stButton button,
    .stApp .st-key-topbar_overview_btn .stButton button[data-testid] {{
        background: transparent !important;
        border: none !important;
        padding: 0.1rem 0.2rem !important;
        min-height: 1.5rem !important;
        height: 1.5rem !important;
        color: var(--tf-accent-bright) !important;
        font-family: var(--tf-font-sans) !important;
        font-size: 0.94rem !important;
        font-weight: 600 !important;
        box-shadow: none !important;
        border-radius: 3px !important;
    }}

    .stApp .st-key-topbar_overview_btn .stButton button p,
    .stApp .st-key-topbar_overview_btn .stButton button[data-testid] p {{
        color: var(--tf-accent-bright) !important;
        -webkit-text-fill-color: var(--tf-accent-bright) !important;
        font-family: var(--tf-font-sans) !important;
        font-weight: 600 !important;
        font-size: 0.94rem !important;
    }}

    .stApp .st-key-topbar_overview_btn .stButton button:hover {{
        background: transparent !important;
        text-decoration: underline !important;
    }}

    .stApp .st-key-tf_topbar_nav_group .tf-topbar-title {{
        padding-left: 0 !important;
    }}

    .stApp [data-testid="stElementContainer"]:has(> [data-testid="stCustomComponentV1"] iframe[height="0"]),
    .stApp [data-testid="stElementContainer"]:has(iframe[height="0"]),
    .stApp .element-container:has(iframe[height="0"]) {{
        position: absolute !important;
        width: 0 !important;
        height: 0 !important;
        min-height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
        overflow: hidden !important;
        opacity: 0 !important;
        pointer-events: none !important;
    }}

    .tf-topbar-title {{
        display: flex;
        align-items: baseline;
        flex-wrap: wrap;
        gap: 0.45rem;
        color: var(--tf-muted);
        font-family: var(--tf-font-sans) !important;
        font-size: 0.95rem;
        line-height: 1.2;
    }}

    .tf-topbar-loc {{
        color: var(--tf-text);
        font-family: var(--tf-font-sans) !important;
        font-weight: 600;
        font-size: 0.96rem;
        letter-spacing: 0.01em;
    }}

    .tf-topbar-brand {{
        color: var(--tf-text);
        font-style: italic;
        font-weight: 600;
        font-size: 1.06rem;
    }}

    .tf-topbar-ver {{
        color: var(--tf-text-soft);
        font-size: 0.9rem;
        letter-spacing: 0.03em;
    }}

    .tf-topbar-div {{
        color: var(--tf-border);
        margin: 0 0.22rem;
    }}

    .tf-topbar-sub {{
        color: var(--tf-muted);
        font-family: var(--tf-font-sans) !important;
        font-style: normal;
        font-size: 0.9rem;
    }}

    .tf-topbar-status {{
        display: flex;
        align-items: center;
        justify-content: flex-end;
        gap: 0.48rem;
        color: var(--tf-text-soft);
        font-family: var(--tf-font-sans) !important;
        font-size: 0.88rem;
        white-space: nowrap;
    }}

    .tf-dot {{
        display: inline-block;
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: var(--tf-green);
        box-shadow: 0 0 4px rgba(111, 142, 114, 0.45);
        animation: tfPulseSage 4.2s ease-in-out infinite;
    }}

    /* Clean Scoped Sun / Moon Surface Switcher Pill */
    [data-testid="stVerticalBlock"]:has(> .element-container .tf-pill-wrap),
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-pill-wrap) {{
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-warm);
        border-radius: 999px;
        padding: 0.14rem 0.24rem;
        gap: 0 !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-pill-wrap) [data-testid="stHorizontalBlock"],
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-pill-wrap) [data-testid="stHorizontalBlock"] {{
        gap: 0.2rem !important;
        align-items: center !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-pill-wrap) .stButton button,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-pill-wrap) .stButton button {{
        min-height: 1.7rem !important;
        height: 1.7rem !important;
        padding: 0 0.45rem !important;
        border-radius: 999px !important;
        border: none !important;
        background: transparent !important;
        color: var(--tf-muted) !important;
        font-size: 0.85rem !important;
        line-height: 1 !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-pill-wrap) .stButton button p,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-pill-wrap) .stButton button span {{
        color: var(--tf-muted) !important;
        -webkit-text-fill-color: var(--tf-muted) !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-pill-wrap) .stButton button[kind="primary"],
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-pill-wrap) .stButton button[data-testid="stBaseButton-primary"] {{
        background: rgba(180, 131, 90, 0.24) !important;
        border: 1px solid var(--tf-border-warm) !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-pill-wrap) .stButton button[kind="primary"] p,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-pill-wrap) .stButton button[data-testid="stBaseButton-primary"] p,
    [data-testid="stVerticalBlock"]:has(> .element-container .tf-pill-wrap) .stButton button[data-testid="stBaseButton-primary"] span {{
        color: var(--tf-accent-bright) !important;
        -webkit-text-fill-color: var(--tf-accent-bright) !important;
    }}

    /* Overview Integrated Atmospheric Hero Container */
    [data-testid="stVerticalBlock"]:has(> .element-container .tf-hero-stage),
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-hero-stage) {{
        position: relative;
        overflow: hidden;
        padding: 2.2rem 2.4rem 2.1rem;
        margin-bottom: 1.15rem;
        border-radius: 10px;
        border: 1px solid rgba(196, 154, 114, 0.16);
        background-color: #161413;
        box-shadow: 0 12px 32px rgba(6, 5, 4, 0.34);
        animation: tfPageEnter 360ms cubic-bezier(0.22, 1, 0.36, 1) both;
        gap: 0.95rem !important;
    }}

    .tf-hero-stage {{
        position: relative;
        z-index: 2;
        max-width: 500px;
    }}

    .tf-hero-title {{
        margin: 0 !important;
        font-family: var(--tf-font-serif) !important;
        font-size: clamp(2.55rem, 3.9vw, 3.55rem) !important;
        font-weight: 500 !important;
        line-height: 1.04;
        color: #F0EBE3 !important;
    }}

    .tf-hero-tagline {{
        margin: 0.25rem 0 0.85rem;
        font-family: var(--tf-font-serif) !important;
        font-style: italic;
        font-size: clamp(1.32rem, 2.0vw, 1.72rem);
        font-weight: 400;
        line-height: 1.22;
        color: #CCA077 !important;
    }}

    [data-testid="stVerticalBlock"]:has(.tf-hero-stage) .tf-hero-lead,
    [data-testid="stVerticalBlock"]:has(.tf-hero-stage) p {{
        margin: 0;
        font-family: var(--tf-font-serif) !important;
        font-size: 1.07rem;
        line-height: 1.52;
        color: #CBC3B7 !important;
        max-width: 470px;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-hero-stage) .stButton,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-hero-stage) .stButton {{
        position: relative;
        z-index: 2;
        width: fit-content !important;
        margin-top: 0.35rem;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-hero-stage) .stButton button,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-hero-stage) .stButton button {{
        padding: 0.5rem 1.38rem !important;
        min-height: 2.35rem !important;
        border-radius: 999px !important;
        background: rgba(114, 83, 58, 0.58) !important;
        border: 1px solid rgba(204, 160, 119, 0.44) !important;
        color: #EFEAE2 !important;
        font-size: 0.98rem !important;
        font-weight: 500 !important;
        white-space: nowrap !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-hero-stage) .stButton button p,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-hero-stage) .stButton button span {{
        color: #EFEAE2 !important;
        -webkit-text-fill-color: #EFEAE2 !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-hero-stage) .stButton button:hover,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-hero-stage) .stButton button:hover {{
        background: rgba(146, 106, 74, 0.74) !important;
        border-color: rgba(204, 160, 119, 0.72) !important;
    }}

    /* Row 1: Five Feature Cards */
    [data-testid="stVerticalBlock"]:has(> .element-container .tf-feat-card-body),
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-feat-card-body) {{
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-radius: 10px;
        padding: 1.05rem 1.05rem 0.9rem;
        height: 196px !important;
        min-height: 196px !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: space-between !important;
        gap: 0.45rem !important;
        box-shadow: var(--tf-shadow-card);
        transition: border-color 180ms ease, background-color 180ms ease, transform 180ms ease;
        animation: tfPageEnter 380ms cubic-bezier(0.22, 1, 0.36, 1) both;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-feat-card-body):hover,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-feat-card-body):hover {{
        border-color: var(--tf-border-warm);
        background: var(--tf-panel-alt);
        transform: translateY(-2px);
    }}

    .tf-feat-icon {{
        width: 26px;
        height: 26px;
        margin-bottom: 0.52rem;
        color: var(--tf-accent-bright);
    }}

    .tf-feat-title {{
        font-family: var(--tf-font-serif) !important;
        font-size: 1.14rem;
        font-weight: 600;
        line-height: 1.18;
        min-height: 2.38rem;
        color: var(--tf-text);
        margin-bottom: 0.25rem;
    }}

    .tf-feat-desc {{
        font-family: var(--tf-font-serif) !important;
        font-size: 0.9rem;
        line-height: 1.34;
        color: var(--tf-muted);
    }}

    /* Bottom-Right Circular Icon Buttons inside Feature Cards & Module Rows */
    [data-testid="stVerticalBlock"]:has(> .element-container .tf-feat-card-body) > .element-container:has(.stButton),
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-feat-card-body) > [data-testid="stElementContainer"]:has(.stButton) {{
        width: 100% !important;
        display: flex !important;
        justify-content: flex-end !important;
        margin-top: auto !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-feat-card-body) .stButton,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-feat-card-body) .stButton {{
        width: 100% !important;
        display: flex !important;
        justify-content: flex-end !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-panel-head-sentinel) [data-testid="stHorizontalBlock"],
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-panel-head-sentinel) [data-testid="stHorizontalBlock"] {{
        align-items: center !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-feat-card-body) .stButton button,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-feat-card-body) .stButton button,
    [data-testid="stVerticalBlock"]:has(> .element-container .tf-mod-row-btn) .stButton button,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-mod-row-btn) .stButton button {{
        width: 30px !important;
        min-width: 30px !important;
        max-width: 30px !important;
        height: 30px !important;
        min-height: 30px !important;
        padding: 0 !important;
        border-radius: 999px !important;
        border: 1px solid var(--tf-border-warm) !important;
        background: {circle_bg} !important;
        color: var(--tf-accent-bright) !important;
        font-size: 0.9rem !important;
        line-height: 1 !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-feat-card-body) .stButton button p,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-feat-card-body) .stButton button p,
    [data-testid="stVerticalBlock"]:has(> .element-container .tf-mod-row-btn) .stButton button p,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-mod-row-btn) .stButton button p {{
        color: var(--tf-accent-bright) !important;
        -webkit-text-fill-color: var(--tf-accent-bright) !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-feat-card-body) .stButton button:hover,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-feat-card-body) .stButton button:hover,
    [data-testid="stVerticalBlock"]:has(> .element-container .tf-mod-row-btn) .stButton button:hover,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-mod-row-btn) .stButton button:hover {{
        background: {circle_hover_bg} !important;
        border-color: var(--tf-accent-bright) !important;
        transform: none !important;
    }}

    /* Row 2: Lower 3 Workbench Panels */
    [data-testid="stVerticalBlock"]:has(> .element-container .tf-panel-head-sentinel),
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-panel-head-sentinel) {{
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-radius: 10px;
        padding: 1.08rem 1.2rem 1.05rem;
        min-height: 258px;
        box-shadow: var(--tf-shadow-card);
        gap: 0.65rem !important;
        animation: tfPageEnter 400ms cubic-bezier(0.22, 1, 0.36, 1) both;
    }}

    .tf-lower-head-left {{
        display: flex;
        align-items: center;
        gap: 0.55rem;
        font-family: var(--tf-font-serif) !important;
        font-size: 1.2rem;
        font-weight: 500;
        color: var(--tf-text);
        white-space: nowrap;
        padding-top: 0.12rem;
    }}

    .tf-lower-divider {{
        height: 1px;
        background: var(--tf-border-subtle);
        margin: 0.08rem 0 0.28rem;
    }}

    /* Quiet header link buttons ("View All ->", "Clear ->") */
    [data-testid="stVerticalBlock"]:has(> .element-container .tf-head-action) .stButton button,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-head-action) .stButton button {{
        background: transparent !important;
        border: none !important;
        padding: 0.1rem 0.25rem !important;
        min-height: 1.7rem !important;
        color: var(--tf-accent-bright) !important;
        font-size: 0.9rem !important;
        font-weight: 500 !important;
        white-space: nowrap !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-head-action) .stButton button p,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-head-action) .stButton button p {{
        color: var(--tf-accent-bright) !important;
        -webkit-text-fill-color: var(--tf-accent-bright) !important;
        white-space: nowrap !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-head-action) .stButton button:hover,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-head-action) .stButton button:hover {{
        background: {circle_bg} !important;
    }}

    /* Available Modules Row */
    .tf-mod-row-item {{
        display: flex;
        align-items: center;
        gap: 0.62rem;
    }}

    .tf-mod-row-badge {{
        width: 32px;
        height: 32px;
        border-radius: 7px;
        background: rgba(180, 131, 90, 0.10);
        border: 1px solid var(--tf-border-warm);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        color: var(--tf-accent-bright);
        flex-shrink: 0;
    }}

    .tf-mod-row-title {{
        font-family: var(--tf-font-serif) !important;
        font-size: 1.01rem;
        font-weight: 600;
        line-height: 1.15;
        color: var(--tf-text);
    }}

    .tf-mod-row-sub {{
        font-family: var(--tf-font-serif) !important;
        font-size: 0.84rem;
        line-height: 1.22;
        color: var(--tf-muted);
    }}

    /* Simulation Status Thumbnail & Ready Pill */
    .tf-ready-pill {{
        display: inline-flex;
        align-items: center;
        gap: 0.38rem;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        background: rgba(111, 142, 114, 0.14);
        border: 1px solid rgba(111, 142, 114, 0.30);
        font-family: var(--tf-font-serif) !important;
        font-size: 0.86rem;
        color: var(--tf-text-soft);
        margin-left: auto;
    }}

    .tf-sim-thumb {{
        width: 100%;
        aspect-ratio: 14 / 9;
        object-fit: cover;
        border-radius: 7px;
        border: 1px solid var(--tf-border-warm);
        display: block;
    }}

    .tf-sim-title {{
        font-family: var(--tf-font-serif) !important;
        font-size: 1.18rem;
        font-weight: 600;
        color: var(--tf-text);
        margin-bottom: 0.22rem;
    }}

    .tf-sim-desc {{
        font-family: var(--tf-font-serif) !important;
        font-size: 0.93rem;
        line-height: 1.4;
        color: var(--tf-muted);
        margin-bottom: 0.55rem;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-cta-pill) .stButton button,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-cta-pill) .stButton button {{
        border-radius: 999px !important;
        min-height: 2.22rem !important;
        background: {primary_bg} !important;
        border: 1px solid {primary_border} !important;
        color: #EFEAE2 !important;
        font-weight: 500 !important;
        white-space: nowrap !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-cta-pill) .stButton button p,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-cta-pill) .stButton button p {{
        color: #EFEAE2 !important;
        -webkit-text-fill-color: #EFEAE2 !important;
    }}

    [data-testid="stVerticalBlock"]:has(> .element-container .tf-cta-pill) .stButton button:hover,
    [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-cta-pill) .stButton button:hover {{
        background: {primary_hover_bg} !important;
    }}

    /* Recent Activity Timeline */
    .tf-timeline {{
        position: relative;
        padding-left: 0.2rem;
        margin-top: 0.15rem;
    }}

    .tf-timeline-item {{
        position: relative;
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        gap: 0.65rem;
        padding: 0 0 0.85rem 1.25rem;
        border-left: 1px solid var(--tf-border-warm);
        margin-left: 0.32rem;
    }}

    .tf-timeline-item:last-child {{
        border-left-color: transparent;
        padding-bottom: 0.15rem;
    }}

    .tf-timeline-item::before {{
        content: "";
        position: absolute;
        left: -4.5px;
        top: 0.42rem;
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: var(--tf-accent-bright);
    }}

    .tf-timeline-label {{
        font-family: var(--tf-font-serif) !important;
        font-size: 0.98rem;
        line-height: 1.32;
        color: var(--tf-text-soft);
    }}

    .tf-timeline-time {{
        font-family: var(--tf-font-serif) !important;
        font-size: 0.85rem;
        color: var(--tf-muted);
        white-space: nowrap;
        flex-shrink: 0;
    }}

    /* Editorial Page Header (Secondary Modules) */
    .tf-header {{
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        gap: 1.1rem;
        margin: 0 0 1.25rem;
        padding-bottom: 0.9rem;
        border-bottom: 1px solid var(--tf-border-subtle);
        animation: tfPageEnter 360ms cubic-bezier(0.22, 1, 0.36, 1) both;
    }}

    .tf-eyebrow {{
        color: var(--tf-accent-bright);
        font-size: 0.84rem;
        font-weight: 600;
        letter-spacing: 0.11em;
        text-transform: uppercase;
    }}

    .tf-title {{
        margin: 0.18rem 0 0 !important;
        color: var(--tf-text) !important;
        font-size: clamp(1.95rem, 3.0vw, 2.55rem) !important;
        font-weight: 600 !important;
        line-height: 1.1;
    }}

    .tf-subtitle {{
        max-width: 820px;
        margin: 0.36rem 0 0;
        color: var(--tf-muted);
        font-size: 1.06rem;
        line-height: 1.46;
    }}

    .tf-badge {{
        flex-shrink: 0;
        padding: 0.32rem 0.78rem;
        color: var(--tf-text-soft);
        background: rgba(180, 131, 90, 0.12);
        border: 1px solid var(--tf-border-warm);
        border-radius: 5px;
        font-size: 0.82rem;
        font-weight: 600;
        letter-spacing: 0.04em;
    }}

    /* Generic Editorial Instrumentation Cards */
    .tf-card {{
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        min-height: 215px;
        padding: 1.15rem 1.25rem;
        margin-bottom: 0.55rem;
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-top: 2px solid var(--tf-border-warm);
        border-radius: 8px;
        box-shadow: var(--tf-shadow-card);
        transition: border-color 180ms ease, background-color 180ms ease, transform 180ms ease;
        animation: tfPageEnter 380ms cubic-bezier(0.22, 1, 0.36, 1) both;
    }}

    .tf-card:hover {{
        border-color: var(--tf-border-warm);
        border-top-color: var(--tf-accent-bright);
        background: var(--tf-panel-alt);
        transform: translateY(-2px);
    }}

    .tf-card-head {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 0.6rem;
        margin-bottom: 0.35rem;
    }}

    .tf-card-tag {{
        color: var(--tf-accent-bright);
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }}

    .tf-card h3 {{
        color: var(--tf-text);
        font-size: 1.35rem;
        font-weight: 600;
        margin: 0.1rem 0 0.42rem;
    }}

    .tf-card p {{
        color: var(--tf-text-soft);
        font-size: 0.99rem;
        line-height: 1.5;
        margin: 0;
    }}

    .tf-card-meta {{
        display: flex;
        flex-wrap: wrap;
        gap: 1.2rem;
        margin-top: 0.85rem;
        padding-top: 0.65rem;
        border-top: 1px dashed var(--tf-border);
        color: var(--tf-muted);
        font-family: var(--tf-font-serif) !important;
        font-size: 0.86rem;
    }}

    .tf-card-meta strong {{
        display: block;
        margin-top: 0.12rem;
        color: var(--tf-text);
        font-family: var(--tf-font-mono) !important;
        font-size: 0.78rem;
    }}

    /* Section Bars */
    .tf-section-bar {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.4rem 0.9rem;
        margin: 0 0 0.8rem;
        padding: 0.52rem 0.88rem;
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-left: 3px solid var(--tf-accent);
        border-radius: 6px;
        color: var(--tf-text);
        font-size: 0.92rem;
        font-weight: 600;
        letter-spacing: 0.06em;
        text-transform: uppercase;
    }}

    .tf-section-bar .sub {{
        color: var(--tf-muted);
        font-family: var(--tf-font-serif) !important;
        font-style: italic;
        text-transform: none;
        letter-spacing: 0.01em;
        font-size: 0.9rem;
        font-weight: 400;
    }}

    .tf-eq-box {{
        padding: 0.9rem 1.05rem;
        margin: 0.6rem 0 0.9rem;
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-left: 3px solid var(--tf-amber);
        border-radius: 6px;
        line-height: 1.72;
        animation: tfResultReveal 360ms ease both;
    }}

    /* Vertical Stacked Fraction (Vinculum Equation Style) */
    .tf-frac {{
        display: inline-flex !important;
        flex-direction: column !important;
        align-items: center !important;
        justify-content: center !important;
        vertical-align: middle !important;
        margin: 0.08rem 0.24rem !important;
        line-height: 1.18 !important;
        text-align: center !important;
    }}

    .tf-frac-num {{
        display: block !important;
        width: 100% !important;
        padding: 0 0.34rem 0.14rem !important;
        border-bottom: 1.5px solid currentColor !important;
    }}

    .tf-frac-den {{
        display: block !important;
        width: 100% !important;
        padding: 0.14rem 0.34rem 0 !important;
    }}

    .tf-frac-sm {{
        font-size: 0.8em !important;
        margin: 0 0.16rem !important;
    }}

    .tf-frac-sm .tf-frac-num {{
        padding: 0 0.22rem 0.08rem !important;
        border-bottom-width: 1px !important;
    }}

    .tf-frac-sm .tf-frac-den {{
        padding: 0.08rem 0.22rem 0 !important;
    }}

    .tf-result-reveal {{
        animation: tfResultReveal 360ms cubic-bezier(0.22, 1, 0.36, 1) both;
    }}

    /* Undergraduate Worked Solution Steps Card */
    .tf-steps-card {{
        margin-top: 0.95rem;
        margin-bottom: 0.75rem;
        padding: 1.05rem 1.2rem;
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-left: 3px solid var(--tf-accent);
        border-radius: 8px;
        box-shadow: var(--tf-shadow-card);
        animation: tfResultReveal 380ms cubic-bezier(0.22, 1, 0.36, 1) both;
    }}

    .tf-steps-header {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.4rem 0.9rem;
        padding-bottom: 0.55rem;
        margin-bottom: 0.75rem;
        border-bottom: 1px solid var(--tf-border-subtle);
        font-family: var(--tf-font-serif) !important;
        font-size: 1.04rem;
        font-weight: 600;
        color: var(--tf-accent-bright);
    }}

    .tf-steps-sub {{
        font-size: 0.88rem;
        font-style: italic;
        font-weight: 400;
        color: var(--tf-muted);
    }}

    .tf-step-row {{
        display: flex;
        align-items: flex-start;
        gap: 0.85rem;
        padding: 0.55rem 0;
        border-bottom: 1px dashed var(--tf-border);
    }}

    .tf-step-row:last-of-type {{
        border-bottom: none;
        padding-bottom: 0.2rem;
    }}

    .tf-step-num {{
        width: 26px;
        height: 26px;
        border-radius: 999px;
        flex-shrink: 0;
        margin-top: 0.1rem;
        background: rgba(180, 131, 90, 0.15);
        border: 1px solid var(--tf-border-warm);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-family: var(--tf-font-mono) !important;
        font-size: 0.76rem;
        font-weight: 600;
        color: var(--tf-accent-bright);
    }}

    .tf-step-body {{
        flex: 1;
        min-width: 0;
    }}

    .tf-step-title {{
        font-family: var(--tf-font-serif) !important;
        font-size: 1.02rem;
        font-weight: 600;
        color: var(--tf-text);
        margin-bottom: 0.22rem;
    }}

    .tf-step-formula {{
        display: inline-flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.28rem 0.42rem;
        padding: 0.44rem 0.78rem;
        margin-bottom: 0.34rem;
        background: var(--tf-panel-muted);
        border: 1px solid var(--tf-border-subtle);
        border-radius: 5px;
        font-size: 0.84rem;
        line-height: 1.35;
        color: var(--tf-accent-bright);
        overflow-wrap: anywhere;
        max-width: 100%;
    }}

    .tf-eq-grp {{
        display: inline-flex;
        align-items: center;
        gap: 0.24rem;
        white-space: nowrap;
    }}

    .tf-step-detail {{
        font-family: var(--tf-font-serif) !important;
        font-size: 0.97rem;
        line-height: 1.72;
        color: var(--tf-text-soft);
    }}

    .tf-step-takeaway {{
        margin-top: 0.65rem;
        padding: 0.62rem 0.88rem;
        border-radius: 6px;
        background: rgba(111, 142, 114, 0.10);
        border: 1px solid rgba(111, 142, 114, 0.26);
        font-family: var(--tf-font-serif) !important;
        font-size: 0.95rem;
        line-height: 1.72;
        color: var(--tf-text-soft);
    }}

    /* Restrained Warm-Bronze Progress Bar & Informational Notices */
    .stApp [data-testid="stProgress"] > div > div > div > div {{
        background-color: var(--tf-accent) !important;
    }}

    .stApp [data-testid="stAlert"],
    .stApp [data-testid="stAlert"] > div,
    .stApp div[role="alert"] {{
        background: var(--tf-panel) !important;
        background-color: var(--tf-panel) !important;
        border: 1px solid var(--tf-border-warm) !important;
        border-left: 3px solid var(--tf-accent) !important;
        border-radius: 8px !important;
        color: var(--tf-text-soft) !important;
    }}

    .stApp [data-testid="stAlert"] p {{
        color: var(--tf-text-soft) !important;
    }}

    /* Tables */
    .tf-table {{
        width: 100%;
        border-collapse: separate;
        border-spacing: 0;
        overflow: hidden;
        border: 1px solid var(--tf-border-subtle);
        border-radius: 8px;
        font-size: 0.96rem;
        background: var(--tf-panel);
    }}

    .tf-table th {{
        padding: 0.62rem 0.85rem;
        color: var(--tf-accent-bright);
        background: {table_head_bg};
        text-align: left;
        font-size: 0.82rem;
        letter-spacing: 0.07em;
        text-transform: uppercase;
        border-bottom: 1px solid var(--tf-border);
    }}

    .tf-table td {{
        padding: 0.56rem 0.85rem;
        color: var(--tf-text);
        border-top: 1px solid var(--tf-border-subtle);
        overflow-wrap: anywhere;
        font-variant-numeric: tabular-nums !important;
    }}

    .tf-table td.tf-num,
    .tf-table th.tf-num,
    .tf-num-right {{
        text-align: right !important;
        font-variant-numeric: tabular-nums !important;
    }}

    .tf-table tr:nth-child(even) td {{
        background: {table_even_bg};
    }}

    .tf-table tr.active td {{
        background: rgba(180, 131, 90, 0.16);
        color: var(--tf-text);
        font-weight: 600;
    }}

    .tf-hist-item {{
        padding: 0.52rem 0.68rem;
        margin-bottom: 0.42rem;
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-left: 2px solid var(--tf-accent);
        border-radius: 6px;
        animation: tfResultReveal 300ms ease both;
    }}

    .tf-hist-top {{
        display: flex;
        justify-content: space-between;
        gap: 0.5rem;
        color: var(--tf-muted);
        font-family: var(--tf-font-serif) !important;
        font-size: 0.82rem;
    }}

    .tf-hist-val {{
        margin-top: 0.18rem;
        color: var(--tf-accent-bright);
        font-size: 0.72rem;
        overflow-wrap: anywhere;
    }}

    /* Metric Cards */
    [data-testid="stMetric"] {{
        padding: 0.68rem 0.74rem;
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-top: 2px solid var(--tf-border-warm);
        border-radius: 8px;
        box-shadow: var(--tf-shadow-card);
        animation: tfResultReveal 360ms cubic-bezier(0.22, 1, 0.36, 1) both;
        transition: border-color 160ms ease;
    }}

    [data-testid="stMetric"]:hover {{
        border-color: var(--tf-border-warm);
    }}

    [data-testid="stMetricLabel"] p,
    [data-testid="stMetricLabel"] {{
        color: var(--tf-muted) !important;
        font-family: var(--tf-font-serif) !important;
        font-size: 0.76rem !important;
        text-transform: uppercase;
        letter-spacing: 0.025em;
        line-height: 1.24 !important;
        white-space: normal !important;
        word-break: normal !important;
        overflow-wrap: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
    }}

    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] > div {{
        color: var(--tf-text) !important;
        font-size: clamp(0.88rem, 1.08vw, 1.14rem) !important;
        font-weight: 600 !important;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
    }}

    [data-testid="stWidgetLabel"] p {{
        color: var(--tf-text-soft) !important;
        font-size: 0.98rem !important;
        font-weight: 500;
    }}

    input, textarea,
    div[data-baseweb="select"] > div {{
        background-color: {input_bg} !important;
        color: var(--tf-text) !important;
        border-color: {input_border} !important;
        border-radius: 6px !important;
    }}

    div[data-baseweb="select"] svg {{
        color: var(--tf-text-soft) !important;
        fill: var(--tf-text-soft) !important;
    }}

    div[data-baseweb="popover"] ul,
    div[data-baseweb="popover"] li,
    ul[role="listbox"] {{
        background-color: var(--tf-panel) !important;
        color: var(--tf-text) !important;
    }}

    .stNumberInput button,
    [data-testid="stNumberInputStepDown"],
    [data-testid="stNumberInputStepUp"] {{
        background-color: {btn_bg} !important;
        color: {btn_text} !important;
        border-color: {input_border} !important;
    }}

    .stNumberInput button:hover,
    [data-testid="stNumberInputStepDown"]:hover,
    [data-testid="stNumberInputStepUp"]:hover {{
        background-color: {btn_hover_bg} !important;
        color: var(--tf-accent-bright) !important;
    }}

    .stNumberInput button svg,
    [data-testid="stNumberInputStepDown"] svg,
    [data-testid="stNumberInputStepUp"] svg {{
        fill: {btn_text} !important;
        color: {btn_text} !important;
    }}

    input:focus, textarea:focus {{
        border-color: var(--tf-accent) !important;
        box-shadow: 0 0 0 1px var(--tf-accent) !important;
    }}

    .stSlider [data-baseweb="slider"] div[role="slider"] {{
        background: var(--tf-accent) !important;
        border-color: var(--tf-accent-bright) !important;
    }}

    .stSlider [data-baseweb="slider"] > div > div > div:first-child {{
        background: linear-gradient(90deg, var(--tf-accent), var(--tf-accent-bright)) !important;
    }}

    .stSlider [data-testid="stThumbValue"] {{
        color: var(--tf-accent-bright) !important;
    }}

    /* High-Specificity General Buttons (Eliminates Stock Streamlit Coral-Red and Light-Mode Contrast Leaks) */
    .stApp .stButton button,
    .stApp .stButton button[data-testid="stBaseButton-secondary"],
    .stApp [data-testid="stDownloadButton"] > button {{
        min-height: 2.38rem;
        color: {btn_text} !important;
        background: {btn_bg} !important;
        border: 1px solid {btn_border} !important;
        border-radius: 6px;
        font-family: var(--tf-font-serif) !important;
        font-size: 0.98rem;
        font-weight: 500;
        letter-spacing: 0.01em;
        transition: border-color 160ms ease, background-color 160ms ease, transform 120ms ease;
    }}

    .stApp .stButton button[data-testid="stBaseButton-secondary"] p,
    .stApp .stButton button[data-testid="stBaseButton-secondary"] span,
    .stApp [data-testid="stDownloadButton"] > button p {{
        color: {btn_text} !important;
        -webkit-text-fill-color: {btn_text} !important;
    }}

    .stApp .stButton button:hover,
    .stApp .stButton button[data-testid="stBaseButton-secondary"]:hover,
    .stApp [data-testid="stDownloadButton"] > button:hover {{
        color: {btn_text} !important;
        border-color: var(--tf-accent) !important;
        background: {btn_hover_bg} !important;
    }}

    .stApp .stButton button[kind="primary"],
    .stApp .stButton button[data-testid="stBaseButton-primary"] {{
        color: #EFEAE2 !important;
        background: {primary_bg} !important;
        border: 1px solid {primary_border} !important;
        font-weight: 600 !important;
    }}

    .stApp .stButton button[kind="primary"] p,
    .stApp .stButton button[kind="primary"] span,
    .stApp .stButton button[data-testid="stBaseButton-primary"] p,
    .stApp .stButton button[data-testid="stBaseButton-primary"] span {{
        color: #EFEAE2 !important;
        -webkit-text-fill-color: #EFEAE2 !important;
    }}

    .stApp .stButton button[kind="primary"]:hover,
    .stApp .stButton button[data-testid="stBaseButton-primary"]:hover {{
        background: {primary_hover_bg} !important;
    }}

    /* High-Specificity Scoped Overrides (Win Over General stButton Rules in Both Modes) */
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-pill-wrap) .stButton button,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-pill-wrap) .stButton button {{
        min-height: 1.72rem !important;
        height: 1.72rem !important;
        padding: 0 0.45rem !important;
        border-radius: 999px !important;
        border: none !important;
        background: transparent !important;
        color: var(--tf-muted) !important;
    }}

    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-pill-wrap) .stButton button p,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-pill-wrap) .stButton button p {{
        color: var(--tf-muted) !important;
        -webkit-text-fill-color: var(--tf-muted) !important;
    }}

    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-pill-wrap) .stButton button[data-testid="stBaseButton-primary"],
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-pill-wrap) .stButton button[data-testid="stBaseButton-primary"] {{
        background: rgba(180, 131, 90, 0.24) !important;
        border: 1px solid var(--tf-border-warm) !important;
    }}

    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-pill-wrap) .stButton button[data-testid="stBaseButton-primary"] p,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-pill-wrap) .stButton button[data-testid="stBaseButton-primary"] p {{
        color: var(--tf-accent-bright) !important;
        -webkit-text-fill-color: var(--tf-accent-bright) !important;
    }}

    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-hero-stage) .stButton button,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-hero-stage) .stButton button {{
        padding: 0.5rem 1.38rem !important;
        min-height: 2.35rem !important;
        border-radius: 999px !important;
        background: rgba(114, 83, 58, 0.58) !important;
        border: 1px solid rgba(204, 160, 119, 0.44) !important;
        color: #EFEAE2 !important;
    }}

    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-hero-stage) .stButton button p,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-hero-stage) .stButton button p {{
        color: #EFEAE2 !important;
        -webkit-text-fill-color: #EFEAE2 !important;
    }}

    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-hero-stage) .stButton button:hover,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-hero-stage) .stButton button:hover {{
        background: rgba(146, 106, 74, 0.76) !important;
        border-color: rgba(204, 160, 119, 0.72) !important;
    }}

    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-feat-card-body) .stButton button,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-feat-card-body) .stButton button,
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-mod-row-btn) .stButton button,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-mod-row-btn) .stButton button {{
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        margin-left: auto !important;
        width: 30px !important;
        min-width: 30px !important;
        max-width: 30px !important;
        height: 30px !important;
        min-height: 30px !important;
        padding: 0 !important;
        border-radius: 999px !important;
        border: 1px solid var(--tf-border-warm) !important;
        background: {circle_bg} !important;
        color: var(--tf-accent-bright) !important;
    }}

    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-feat-card-body) .stButton button > div,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-feat-card-body) .stButton button > div,
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-mod-row-btn) .stButton button > div,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-mod-row-btn) .stButton button > div {{
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        width: 100% !important;
        height: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
    }}

    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-feat-card-body) .stButton button p,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-feat-card-body) .stButton button p,
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-mod-row-btn) .stButton button p,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-mod-row-btn) .stButton button p {{
        color: var(--tf-accent-bright) !important;
        -webkit-text-fill-color: var(--tf-accent-bright) !important;
        margin: 0 !important;
        padding: 0 !important;
        line-height: 1 !important;
        font-size: 0.92rem !important;
    }}

    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-feat-card-body) .stButton button:hover,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-feat-card-body) .stButton button:hover,
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-mod-row-btn) .stButton button:hover,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-mod-row-btn) .stButton button:hover {{
        background: {circle_hover_bg} !important;
        border-color: var(--tf-accent-bright) !important;
    }}

    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-mod-row-btn) .stButton,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-mod-row-btn) .stButton {{
        width: 100% !important;
        display: flex !important;
        justify-content: flex-end !important;
    }}

    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-head-action) .stButton,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-head-action) .stButton {{
        width: 100% !important;
        display: flex !important;
        justify-content: flex-start !important;
    }}

    .stApp .st-key-ov_view_all_btn button,
    .stApp .st-key-ov_clear_activity button,
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-head-action) .stButton button,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-head-action) .stButton button {{
        background: transparent !important;
        border: none !important;
        padding: 0.05rem 0.1rem !important;
        min-height: 1.5rem !important;
        height: 1.5rem !important;
        width: auto !important;
        min-width: max-content !important;
        margin-left: 0 !important;
        color: var(--tf-accent-bright) !important;
        font-size: 0.88rem !important;
        white-space: nowrap !important;
        overflow: visible !important;
    }}

    .stApp .st-key-ov_view_all_btn button div,
    .stApp .st-key-ov_clear_activity button div,
    .stApp .st-key-ov_view_all_btn button p,
    .stApp .st-key-ov_clear_activity button p,
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-head-action) .stButton button p,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-head-action) .stButton button p {{
        color: var(--tf-accent-bright) !important;
        -webkit-text-fill-color: var(--tf-accent-bright) !important;
        white-space: nowrap !important;
        overflow: visible !important;
        text-overflow: clip !important;
    }}

    .stApp .st-key-ov_open_bf3d_card button,
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-cta-pill) .stButton button,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-cta-pill) .stButton button {{
        border-radius: 999px !important;
        min-height: 2.15rem !important;
        padding: 0.32rem 0.65rem !important;
        font-size: 0.87rem !important;
        background: {primary_bg} !important;
        border: 1px solid {primary_border} !important;
        color: #EFEAE2 !important;
        white-space: nowrap !important;
        overflow: visible !important;
    }}

    .stApp .st-key-ov_open_bf3d_card button p,
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-cta-pill) .stButton button p,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-cta-pill) .stButton button p {{
        color: #EFEAE2 !important;
        -webkit-text-fill-color: #EFEAE2 !important;
        font-size: 0.87rem !important;
        white-space: nowrap !important;
        overflow: visible !important;
        text-overflow: clip !important;
    }}

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 6px;
        border-bottom: 1px solid var(--tf-border-subtle);
        padding-bottom: 4px;
    }}

    .stTabs [data-baseweb="tab"] {{
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-radius: 6px 6px 0 0;
        color: var(--tf-muted);
        padding: 7px 15px;
        font-family: var(--tf-font-serif) !important;
        font-size: 1.0rem;
        font-weight: 500;
        transition: background-color 160ms ease, border-color 160ms ease, color 160ms ease;
    }}

    .stTabs [aria-selected="true"] {{
        background: rgba(180, 131, 90, 0.14) !important;
        border-color: var(--tf-accent) !important;
        color: var(--tf-text) !important;
        font-weight: 600;
    }}

    [data-testid="stPlotlyChart"] {{
        padding: 0.45rem;
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-radius: 8px;
        box-shadow: var(--tf-shadow-card);
        animation: tfResultReveal 380ms ease both;
    }}

    [data-testid="stExpander"] {{
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-radius: 8px;
        transition: border-color 160ms ease;
    }}

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary:hover,
    [data-testid="stExpander"] details[open] > summary {{
        background: transparent !important;
        color: var(--tf-text) !important;
    }}

    [data-testid="stExpander"]:hover {{
        border-color: var(--tf-border-warm);
    }}

    /* Founder Editorial Profile Presentation */
    .tf-founder-shell {{
        display: grid;
        grid-template-columns: minmax(260px, 360px) minmax(0, 1fr);
        gap: 2rem;
        align-items: start;
        padding: 1.5rem 1.65rem;
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-top: 2px solid var(--tf-accent);
        border-radius: 8px;
        box-shadow: var(--tf-shadow-card);
        animation: tfPageEnter 420ms cubic-bezier(0.22, 1, 0.36, 1) both;
    }}

    .tf-founder-frame {{
        position: relative;
        padding: 10px;
        background: var(--tf-panel-muted);
        border: 1px solid var(--tf-border-warm);
        border-radius: 6px;
        overflow: hidden;
        transition: border-color 220ms ease, box-shadow 220ms ease;
    }}

    .tf-founder-frame:hover {{
        border-color: var(--tf-accent-bright);
        box-shadow: 0 10px 24px rgba(0, 0, 0, 0.25);
    }}

    .tf-founder-photo,
    .tf-ov-hero-photo img {{
        filter: contrast(0.97) saturate(0.94);
        image-rendering: auto;
    }}

    .tf-founder-photo {{
        display: block;
        width: 100%;
        height: auto;
        aspect-ratio: 3 / 2;
        object-fit: cover;
        object-position: 46% 24%;
        border-radius: 4px;
        transition: transform 360ms cubic-bezier(0.22, 1, 0.36, 1);
    }}

    .tf-founder-frame:hover .tf-founder-photo {{
        transform: scale(1.015);
    }}

    .tf-founder-caption {{
        margin-top: 0.55rem;
        padding-top: 0.45rem;
        border-top: 1px dashed var(--tf-border);
        font-family: var(--tf-font-serif) !important;
        font-style: italic;
        font-size: 0.9rem;
        color: var(--tf-muted);
        text-align: center;
    }}

    .tf-founder-role {{
        color: var(--tf-accent-bright);
        font-family: var(--tf-font-serif) !important;
        font-size: 0.92rem;
        font-weight: 600;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        margin-bottom: 0.25rem;
    }}

    .tf-founder-name {{
        font-family: var(--tf-font-serif) !important;
        font-size: clamp(1.9rem, 2.8vw, 2.4rem);
        font-weight: 600;
        line-height: 1.12;
        color: var(--tf-text);
        margin: 0 0 0.35rem;
    }}

    .tf-founder-affil {{
        font-family: var(--tf-font-serif) !important;
        font-style: italic;
        font-size: 1.06rem;
        color: var(--tf-amber);
        margin-bottom: 1rem;
        padding-bottom: 0.75rem;
        border-bottom: 1px solid var(--tf-border-subtle);
    }}

    .tf-founder-bio p {{
        font-family: var(--tf-font-serif) !important;
        font-size: 1.08rem;
        line-height: 1.65;
        color: var(--tf-text-soft);
        margin: 0 0 0.85rem;
    }}

    .tf-founder-quote {{
        margin-top: 1.1rem;
        padding: 0.85rem 1.05rem;
        background: rgba(180, 131, 90, 0.08);
        border-left: 3px solid var(--tf-accent);
        border-radius: 5px;
        font-family: var(--tf-font-serif) !important;
        font-style: italic;
        font-size: 1.05rem;
        line-height: 1.55;
        color: var(--tf-text);
    }}

    .tf-footer {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.6rem 1.2rem;
        margin-top: 2.1rem;
        padding-top: 0.88rem;
        border-top: 1px solid var(--tf-border-subtle);
        color: var(--tf-muted);
        font-family: var(--tf-font-serif) !important;
        font-size: 0.94rem;
    }}

    .tf-footer-strong {{
        color: var(--tf-text-soft);
        font-style: italic;
        font-weight: 500;
    }}

    /* Clean Tooltip Styling */
    [data-baseweb="tooltip"] div {{
        background: var(--tf-panel-alt) !important;
        color: var(--tf-text) !important;
        border: 1px solid var(--tf-border-warm) !important;
        font-family: var(--tf-font-serif) !important;
    }}

    .stApp header[data-testid="stHeader"],
    .stApp [data-testid="stAppToolbar"],
    .stApp .stAppToolbar {{
        background: transparent !important;
        pointer-events: none !important;
        height: 22px !important;
        min-height: 22px !important;
        overflow: visible !important;
    }}

    /* Always keep Sidebar Expand & Collapse toggle controls visible and clickable in Dark and Light mode */
    .stApp [data-testid="stExpandSidebarButton"],
    .stApp [data-testid="stExpandSidebarButton"] button,
    .stApp [data-testid="stSidebarCollapseButton"],
    .stApp [data-testid="stSidebarCollapseButton"] button {{
        opacity: 1 !important;
        visibility: visible !important;
        pointer-events: auto !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
    }}

    .stApp [data-testid="stExpandSidebarButton"] {{
        position: fixed !important;
        top: 0.72rem !important;
        left: 0.85rem !important;
        z-index: 1000020 !important;
    }}

    .stApp button[data-testid="stExpandSidebarButton"],
    .stApp [data-testid="stExpandSidebarButton"] button,
    .stApp button[data-testid="stSidebarCollapseButton"],
    .stApp [data-testid="stSidebarCollapseButton"] button {{
        width: 34px !important;
        height: 34px !important;
        min-height: 34px !important;
        padding: 0 !important;
        border-radius: 7px !important;
        background: var(--tf-panel) !important;
        border: 1px solid var(--tf-accent) !important;
        color: var(--tf-accent-bright) !important;
        box-shadow: var(--tf-shadow-card) !important;
    }}

    .stApp [data-testid="stExpandSidebarButton"] span,
    .stApp [data-testid="stExpandSidebarButton"] svg,
    .stApp [data-testid="stSidebarCollapseButton"] span,
    .stApp [data-testid="stSidebarCollapseButton"] svg {{
        color: var(--tf-accent-bright) !important;
        -webkit-text-fill-color: var(--tf-accent-bright) !important;
        fill: var(--tf-accent-bright) !important;
    }}

    .stApp button[data-testid="stExpandSidebarButton"]:hover,
    .stApp [data-testid="stExpandSidebarButton"] button:hover {{
        background: var(--tf-panel-alt) !important;
        border-color: var(--tf-accent-bright) !important;
    }}

    /* Hide secondary Streamlit deploy/menu chrome and prevent invisible hitbox overlay over top-right controls */
    .stApp [data-testid="stToolbarActions"],
    .stApp [data-testid="stDeployButton"],
    .stApp [data-testid="stAppDeployButton"],
    .stApp [data-testid="stMainMenu"] {{
        opacity: 0 !important;
        pointer-events: none !important;
        transition: opacity 180ms ease !important;
    }}
    .stApp header[data-testid="stHeader"]:hover [data-testid="stToolbarActions"],
    .stApp header[data-testid="stHeader"]:hover [data-testid="stDeployButton"],
    .stApp header[data-testid="stHeader"]:hover [data-testid="stAppDeployButton"],
    .stApp header[data-testid="stHeader"]:hover [data-testid="stMainMenu"] {{
        opacity: 1 !important;
        pointer-events: auto !important;
    }}

    /* Keep the navigation below Streamlit's header so the drawer button receives taps. */
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-topbar-sentinel),
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-topbar-sentinel) {{
        position: relative;
        z-index: 3;
    }}

    /* Global horizontal-overflow protection and scrollable math expressions */
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {{
        overflow-x: clip !important;
    }}

    .tf-step-formula {{
        overflow-x: auto !important;
        max-width: 100% !important;
        -webkit-overflow-scrolling: touch;
    }}

    .stApp .katex-display {{
        overflow-x: auto !important;
        overflow-y: hidden !important;
        max-width: 100% !important;
        padding: 0.2rem 0;
        -webkit-overflow-scrolling: touch;
    }}

    @media (min-width: 961px) {{
        .stApp:has([data-testid="stSidebar"][data-collapsed="true"]) .tf-topbar-title,
        .stApp:has([data-testid="stSidebar"][aria-expanded="false"]) .tf-topbar-title {{
            padding-left: 0;
        }}
    }}

    /* Mobile & Tablet Swipeable Navigation Bar (Hidden on Desktop >= 961px) */
    @media (min-width: 961px) {{
        .stApp .st-key-tf_mobile_nav_bar {{
            display: none !important;
        }}
    }}

    @media (max-width: 960px) {{
        .block-container,
        [data-testid="stMainBlockContainer"] {{
            padding-top: 0.68rem !important;
            padding-left: 1rem !important;
            padding-right: 1rem !important;
            padding-bottom: 1.65rem !important;
        }}

        .stApp [data-testid="stExpandSidebarButton"] {{
            top: 0.56rem !important;
            left: 0.72rem !important;
        }}

        /* Let the module selector scroll behind the same 52px bar reserved by Lab. */
        .stApp:has(.st-key-tf_mod_select_calc) [data-testid="stLayoutWrapper"]:has(> .st-key-tf_topbar_container) {{
            position: sticky;
            top: 0;
            z-index: 3;
        }}

        .stApp:has(.st-key-tf_mod_select_calc) .st-key-tf_topbar_container {{
            background: var(--tf-bg);
            padding-top: 7px;
            min-height: 52px;
        }}

        .stApp button[data-testid="stExpandSidebarButton"],
        .stApp [data-testid="stExpandSidebarButton"] button {{
            width: 38px !important;
            height: 38px !important;
            min-height: 38px !important;
        }}

        .stApp .st-key-tf_topbar_container .st-key-tf_topbar_nav_group,
        .tf-topbar-title {{
            padding-left: 2.85rem;
        }}

        .stApp .st-key-tf_mobile_nav_bar {{
            display: flex !important;
            flex-direction: row !important;
            flex-wrap: nowrap !important;
            align-items: center !important;
            gap: 0.42rem !important;
            overflow-x: auto !important;
            overflow-y: hidden !important;
            -webkit-overflow-scrolling: touch;
            scrollbar-width: none;
            -ms-overflow-style: none;
            padding: 0.15rem 0.1rem 0.58rem !important;
            margin-bottom: 0.68rem !important;
            border-bottom: 1px solid var(--tf-border-subtle);
        }}

        .stApp .st-key-tf_mobile_nav_bar::-webkit-scrollbar {{
            display: none;
        }}

        .stApp .st-key-tf_mobile_nav_bar > *,
        .stApp .st-key-tf_mobile_nav_bar [data-testid="stElementContainer"],
        .stApp .st-key-tf_mobile_nav_bar .element-container,
        .stApp .st-key-tf_mobile_nav_bar .stButton {{
            flex: 0 0 auto !important;
            width: auto !important;
            min-width: max-content !important;
        }}

        .stApp .st-key-tf_mobile_nav_bar .stButton button {{
            min-height: 2.25rem !important;
            height: 2.25rem !important;
            width: auto !important;
            padding: 0.3rem 0.85rem !important;
            border-radius: 999px !important;
            font-size: 0.94rem !important;
            line-height: 1 !important;
            white-space: nowrap !important;
            background: var(--tf-panel) !important;
            border: 1px solid var(--tf-border-subtle) !important;
            color: var(--tf-text-soft) !important;
        }}

        .stApp .st-key-tf_mobile_nav_bar .stButton button p,
        .stApp .st-key-tf_mobile_nav_bar .stButton button span {{
            white-space: nowrap !important;
            font-size: 0.94rem !important;
        }}

        .stApp .st-key-tf_mobile_nav_bar .stButton button[kind="primary"],
        .stApp .st-key-tf_mobile_nav_bar .stButton button[data-testid="stBaseButton-primary"] {{
            background: {primary_bg} !important;
            border: 1px solid {primary_border} !important;
            color: #EFEAE2 !important;
            font-weight: 600 !important;
        }}

        .stApp .st-key-tf_mobile_nav_bar .stButton button[kind="primary"] p,
        .stApp .st-key-tf_mobile_nav_bar .stButton button[data-testid="stBaseButton-primary"] p {{
            color: #EFEAE2 !important;
            -webkit-text-fill-color: #EFEAE2 !important;
        }}

        .tf-founder-shell {{
            grid-template-columns: 1fr;
            gap: 1.35rem;
        }}

        .tf-founder-frame {{
            max-width: 360px;
            margin: 0 auto;
        }}

        [data-testid="stVerticalBlock"]:has(> .element-container .tf-hero-stage),
        [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-hero-stage) {{
            padding: 1.5rem 1.35rem;
        }}
    }}

    @media (max-width: 768px) {{
        .tf-header {{
            flex-direction: column;
            align-items: flex-start;
            gap: 0.65rem;
            margin-bottom: 1rem;
            padding-bottom: 0.72rem;
        }}

        .stApp .st-key-tf_topbar_container .st-key-tf_topbar_nav_group,
        .stApp .st-key-tf_topbar_container .tf-topbar-title {{
            padding-left: 2.65rem;
        }}

        .stApp .st-key-tf_topbar_nav_group .tf-topbar-div {{
            display: inline !important;
        }}

        .tf-topbar-sub {{
            display: none !important;
        }}

        .stApp .st-key-tf_topbar_container [data-testid="stHorizontalBlock"] {{
            flex-direction: row !important;
            flex-wrap: nowrap !important;
            align-items: center !important;
            gap: 0.4rem !important;
        }}

        .stApp .st-key-tf_topbar_container [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child {{
            flex: 1 1 auto !important;
            width: auto !important;
            min-width: 0 !important;
        }}

        .stApp .st-key-tf_topbar_container [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:not(:first-child) {{
            flex: 0 0 auto !important;
            width: auto !important;
            min-width: max-content !important;
        }}

        .stApp .st-key-tf_theme_pill_container [data-testid="stHorizontalBlock"] {{
            flex-direction: row !important;
            flex-wrap: nowrap !important;
            align-items: center !important;
            gap: 0.16rem !important;
            width: auto !important;
        }}

        .stApp .st-key-tf_theme_pill_container [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
            flex: 0 0 auto !important;
            width: 34px !important;
            min-width: 34px !important;
        }}

        /* Touch-friendly sidebar drawer & stepper buttons; prevent iOS auto-zoom on input focus */
        [data-testid="stSidebar"][data-collapsed="false"],
        [data-testid="stSidebar"][aria-expanded="true"] {{
            width: min(264px, 84vw) !important;
            min-width: min(264px, 84vw) !important;
            max-width: min(264px, 84vw) !important;
            flex: 0 0 min(264px, 84vw) !important;
        }}

        .stApp .st-key-tf_sidebar_nav .stButton button {{
            min-height: 2.5rem !important;
            height: auto !important;
            padding: 0.42rem 0.78rem !important;
        }}

        .stApp input,
        .stApp textarea {{
            font-size: 16px !important;
        }}

        .stNumberInput button,
        [data-testid="stNumberInputStepDown"],
        [data-testid="stNumberInputStepUp"] {{
            min-width: 38px !important;
            min-height: 38px !important;
        }}

        .stTabs [data-baseweb="tab-list"] {{
            overflow-x: auto !important;
            overflow-y: hidden !important;
            flex-wrap: nowrap !important;
            -webkit-overflow-scrolling: touch;
            scrollbar-width: none;
            padding-bottom: 6px;
        }}

        .stTabs [data-baseweb="tab-list"]::-webkit-scrollbar {{
            display: none;
        }}

        .stTabs [data-baseweb="tab"] {{
            flex: 0 0 auto !important;
            white-space: nowrap !important;
            padding: 8px 13px !important;
            font-size: 0.94rem !important;
        }}

        /* Hide tiny hover modebar on touch screens so chart titles stay crisp and unobstructed */
        .stApp .js-plotly-plot .plotly .modebar {{
            display: none !important;
        }}

        /* Ensure Three.js embedded 3D frames stay comfortably within phone viewport so page scrolls smoothly */
        .stApp iframe {{
            height: clamp(500px, 74dvh, 630px) !important;
            min-height: 480px !important;
        }}
    }}

    @media (max-width: 640px) {{
        .block-container,
        [data-testid="stMainBlockContainer"] {{
            padding-left: 0.72rem !important;
            padding-right: 0.72rem !important;
        }}

        .tf-topbar-title {{
            font-size: 0.92rem;
            gap: 0.35rem;
        }}

        .tf-topbar-brand {{
            font-size: 1.0rem;
        }}

        .tf-topbar-status {{
            font-size: 0.84rem;
            gap: 0.34rem;
        }}

        [data-testid="stVerticalBlock"]:has(> .element-container .tf-hero-stage),
        [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-hero-stage) {{
            padding: 1.25rem 1.05rem 1.15rem !important;
            gap: 0.72rem !important;
        }}

        .tf-hero-title {{
            font-size: 2.12rem !important;
        }}

        .tf-hero-tagline {{
            font-size: 1.18rem !important;
            margin: 0.18rem 0 0.52rem !important;
        }}

        [data-testid="stVerticalBlock"]:has(.tf-hero-stage) .tf-hero-lead,
        [data-testid="stVerticalBlock"]:has(.tf-hero-stage) p {{
            font-size: 0.98rem !important;
            line-height: 1.46 !important;
        }}

        /* 2-column responsive grid for Overview Feature Cards */
        .stApp .st-key-ov_feat_grid [data-testid="stHorizontalBlock"] {{
            display: grid !important;
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
            gap: 0.55rem !important;
            align-items: stretch !important;
        }}

        .stApp .st-key-ov_feat_grid [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
            width: 100% !important;
            min-width: 0 !important;
            display: flex !important;
            flex-direction: column !important;
        }}

        .stApp .st-key-ov_feat_grid [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child {{
            grid-column: 1 / -1 !important;
        }}

        .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-feat-card-body),
        .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-feat-card-body) {{
            height: 100% !important;
            min-height: 136px !important;
            padding: 0.85rem 0.85rem 0.72rem !important;
            gap: 0.5rem !important;
        }}

        .tf-feat-title {{
            font-size: 1.04rem;
            min-height: auto;
            margin-bottom: 0.18rem;
        }}

        .tf-feat-desc {{
            font-size: 0.84rem;
            margin-bottom: 0.38rem;
        }}

        /* Keep Available Modules rows and Simulation Status header strictly grid-aligned on phones */
        .stApp .st-key-ov_avail_panel [data-testid="stHorizontalBlock"] {{
            display: grid !important;
            grid-template-columns: minmax(0, 1fr) 40px !important;
            align-items: center !important;
            gap: 0.5rem !important;
        }}

        .stApp .st-key-ov_avail_panel [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
            width: 100% !important;
            min-width: 0 !important;
            flex: none !important;
        }}

        .stApp .st-key-ov_sim_head [data-testid="stHorizontalBlock"] {{
            display: grid !important;
            grid-template-columns: minmax(0, 1fr) auto !important;
            align-items: center !important;
            gap: 0.5rem !important;
        }}

        .stApp .st-key-ov_sim_head [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
            width: auto !important;
            min-width: 0 !important;
            flex: none !important;
        }}

        .tf-lower-head-left {{
            white-space: normal;
            font-size: 1.1rem;
        }}

        .tf-ready-pill {{
            margin-left: 0 !important;
        }}

        .stApp .st-key-ov_sim_body [data-testid="stHorizontalBlock"] {{
            display: grid !important;
            grid-template-columns: 92px minmax(0, 1fr) !important;
            gap: 0.75rem !important;
            align-items: center !important;
        }}

        .stApp .st-key-ov_sim_body [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
            width: 100% !important;
            min-width: 0 !important;
        }}

        .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-feat-card-body) .stButton button,
        .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-feat-card-body) .stButton button,
        .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-mod-row-btn) .stButton button,
        .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-mod-row-btn) .stButton button {{
            width: 34px !important;
            min-width: 34px !important;
            max-width: 34px !important;
            height: 34px !important;
            min-height: 34px !important;
        }}

        [data-testid="stVerticalBlock"]:has(> .element-container .tf-panel-head-sentinel),
        [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-panel-head-sentinel) {{
            min-height: auto !important;
            padding: 0.95rem 0.95rem 0.9rem !important;
        }}

        /* 2-column responsive grids for preset strips and leaf metric rows */
        .stApp .st-key-igl_presets [data-testid="stHorizontalBlock"],
        .stApp .st-key-pv_presets [data-testid="stHorizontalBlock"],
        .stApp .st-key-bal_presets [data-testid="stHorizontalBlock"] {{
            display: grid !important;
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
            gap: 0.45rem !important;
        }}

        .stApp .st-key-igl_presets [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
        .stApp .st-key-pv_presets [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
        .stApp .st-key-bal_presets [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
            width: 100% !important;
            min-width: 0 !important;
        }}

        .stApp [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]):not(:has([data-testid="stHorizontalBlock"])) {{
            display: grid !important;
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
            gap: 0.5rem !important;
        }}

        .stApp [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]):not(:has([data-testid="stHorizontalBlock"])) > [data-testid="stColumn"] {{
            width: 100% !important;
            min-width: 0 !important;
        }}

        [data-testid="stMetric"] {{
            padding: 0.58rem 0.65rem !important;
        }}

        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] > div {{
            font-size: 0.98rem !important;
        }}

        /* Scrollable horizontal Sankey container so flow labels stay crisp on narrow phones */
        .stApp .st-key-bfs_sankey_wrap {{
            overflow-x: auto !important;
            -webkit-overflow-scrolling: touch;
            border-radius: 8px;
        }}

        .stApp .st-key-bfs_sankey_wrap [data-testid="stPlotlyChart"] {{
            min-width: 760px !important;
        }}

        .tf-mobile-swipe-hint {{
            display: block !important;
            font-size: 0.8rem;
            font-style: italic;
            color: var(--tf-muted);
            margin-bottom: 0.25rem;
        }}

        /* Compact step cards, equations, cards, and scrollable tables */
        .tf-card {{
            min-height: auto !important;
            padding: 0.95rem 1rem;
        }}

        .tf-steps-card {{
            padding: 0.88rem 0.9rem;
        }}

        .tf-step-row {{
            gap: 0.6rem;
        }}

        .tf-step-num {{
            width: 22px;
            height: 22px;
            font-size: 0.72rem;
        }}

        .tf-step-formula {{
            font-size: 0.78rem;
            padding: 0.38rem 0.56rem;
        }}

        .tf-table {{
            display: block !important;
            overflow-x: auto !important;
            -webkit-overflow-scrolling: touch;
            max-width: 100% !important;
        }}

        .tf-table th,
        .tf-table td {{
            padding: 0.44rem 0.56rem;
            font-size: 0.85rem;
        }}

        .tf-founder-shell {{
            padding: 1rem 0.95rem;
            gap: 1.05rem;
        }}

        .tf-footer {{
            margin-top: 1.35rem;
            font-size: 0.85rem;
            gap: 0.35rem 0.8rem;
        }}
    }}

    @media (min-width: 641px) {{
        .tf-mobile-swipe-hint {{
            display: none !important;
        }}
    }}

    /* Authentication Gate & Member Profile Card */
    .stApp:has(.tf-auth-gate-root) [data-testid="stSidebar"],
    .stApp:has(.tf-auth-gate-root) [data-testid="stExpandSidebarButton"],
    .stApp:has(.tf-auth-gate-root) [data-testid="stSidebarCollapseButton"] {{
        display: none !important;
    }}

    .stApp:has(.tf-auth-gate-root) .tf-topbar-title {{
        padding-left: 0 !important;
    }}

    .stApp .st-key-tf_auth_hero_panel {{
        background-color: #161413;
        border: 1px solid rgba(196, 154, 114, 0.22);
        border-radius: 10px;
        padding: 1.75rem 1.75rem 1.65rem;
        box-shadow: var(--tf-shadow-card);
        animation: tfPageEnter 360ms cubic-bezier(0.22, 1, 0.36, 1) both;
    }}

    .tf-auth-hero-title {{
        margin: 0.25rem 0 0.65rem !important;
        font-family: var(--tf-font-serif) !important;
        font-size: clamp(1.95rem, 3.1vw, 2.75rem) !important;
        font-weight: 600 !important;
        line-height: 1.08;
        color: #EFEAE2 !important;
    }}

    .stApp .st-key-tf_auth_hero_panel .tf-eyebrow {{
        color: #C99A70 !important;
    }}

    .tf-auth-wordmark {{
        font: 600 1.6rem/1.2 "STIX Two Text", serif;
        color: #EFEAE2;
        letter-spacing: -0.4px;
    }}
    .tf-auth-brand-row {{
        display: flex;
        align-items: center;
        gap: 0.7rem;
        margin-bottom: 0.35rem;
    }}

    .tf-lab-heading {{
        display: flex;
        align-items: center;
        gap: 0.55rem;
        font: 600 1.5rem/1.2 "STIX Two Text", serif;
    }}
    .stApp .st-key-tf_lab_entry {{
        background: var(--tf-panel);
        border-top: 2px solid var(--tf-border-warm);
        margin-bottom: 0.8rem;
    }}
    .stApp .st-key-tf_lab_entry button {{
        min-height: 44px !important;
    }}
    .stApp .st-key-ov_course_btn button,
    .stApp .st-key-ov_course_btn button p {{
        color: {"#FAF6F0" if is_light else "#1D1B18"} !important;
        -webkit-text-fill-color: {"#FAF6F0" if is_light else "#1D1B18"} !important;
        background-color: {"#92623D" if is_light else "#C99A70"} !important;
    }}
    .stApp .st-key-ov_lab_search input {{
        min-height: 42px;
    }}
    @media (max-width: 600px) {{
        .stApp .st-key-ov_lab_search {{ flex-basis: 100% !important; }}
        .tf-lab-heading {{ font-size: 1.2rem; }}
    }}

    .tf-auth-brand-img {{
        width: 44px;
        height: 44px;
        object-fit: contain;
        display: block;
    }}

    .stApp input::placeholder,
    .stApp textarea::placeholder {{
        color: var(--tf-muted) !important;
        opacity: 0.78 !important;
    }}

    .tf-auth-hero-copy {{
        color: #CBC3B7 !important;
        font-size: 1.03rem !important;
        line-height: 1.54 !important;
        margin: 0 0 1.05rem !important;
    }}

    .tf-auth-highlights {{
        display: grid;
        gap: 0.65rem;
        margin-top: 0.65rem;
    }}

    .tf-auth-hl-item {{
        padding: 0.68rem 0.85rem;
        background: rgba(24, 22, 20, 0.78);
        border: 1px solid rgba(196, 154, 114, 0.20);
        border-left: 3px solid #B4835A;
        border-radius: 6px;
    }}

    .tf-auth-hl-item strong {{
        display: block;
        color: #EFEAE2 !important;
        font-size: 0.98rem;
        margin-bottom: 0.14rem;
    }}

    .tf-auth-hl-item span {{
        display: block;
        color: #C7BEB1 !important;
        font-size: 0.88rem;
        line-height: 1.38;
    }}

    .stApp .st-key-tf_auth_card {{
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-top: 2px solid var(--tf-accent);
        border-radius: 10px;
        padding: 1.45rem 1.55rem 1.25rem;
        box-shadow: var(--tf-shadow-card);
        animation: tfPageEnter 380ms cubic-bezier(0.22, 1, 0.36, 1) both;
    }}

    .tf-auth-card-head h2 {{
        margin: 0.16rem 0 0.22rem !important;
        font-size: 1.72rem !important;
        font-weight: 600 !important;
        color: var(--tf-text) !important;
    }}

    .tf-auth-card-head p {{
        margin: 0 0 0.75rem !important;
        color: var(--tf-muted) !important;
        font-size: 0.96rem !important;
    }}

    .tf-pw-rules {{
        margin: 0.35rem 0 0.75rem;
        padding: 0.68rem 0.8rem;
        background: var(--tf-panel-muted);
        border: 1px solid var(--tf-border-subtle);
        border-radius: 7px;
    }}

    .tf-pw-rules-title {{
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.07em;
        text-transform: uppercase;
        color: var(--tf-accent-bright);
        margin-bottom: 0.42rem;
    }}

    .tf-pw-pills {{
        display: flex;
        flex-wrap: wrap;
        gap: 0.34rem 0.42rem;
    }}

    .tf-pw-pill {{
        display: inline-flex;
        align-items: center;
        gap: 0.28rem;
        padding: 0.16rem 0.52rem;
        border-radius: 999px;
        font-size: 0.8rem;
        border: 1px solid var(--tf-border-subtle);
    }}

    .tf-pw-pill.idle {{
        color: var(--tf-muted);
        background: transparent;
    }}

    .tf-pw-pill.ok {{
        color: var(--tf-green);
        border-color: rgba(111, 142, 114, 0.45);
        background: rgba(111, 142, 114, 0.12);
    }}

    .tf-pw-pill.miss {{
        color: var(--tf-accent-bright);
        border-color: var(--tf-border-warm);
        background: rgba(180, 131, 90, 0.10);
    }}

    .tf-auth-footer-note {{
        margin-top: 0.82rem;
        padding-top: 0.65rem;
        border-top: 1px dashed var(--tf-border);
        font-size: 0.84rem;
        color: var(--tf-muted);
        font-style: italic;
    }}

    /* Member Profile Badge in Sidebar */
    .tf-user-card {{
        display: flex;
        align-items: center;
        gap: 0.65rem;
        padding: 0.58rem 0.68rem;
        margin-bottom: 0.45rem;
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-left: 3px solid var(--tf-accent);
        border-radius: 7px;
    }}

    .tf-user-avatar {{
        width: 32px;
        height: 32px;
        border-radius: 999px;
        flex-shrink: 0;
        background: rgba(180, 131, 90, 0.20);
        border: 1px solid var(--tf-border-warm);
        color: var(--tf-accent-bright);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-family: var(--tf-font-serif) !important;
        font-size: 1.02rem;
        font-weight: 600;
    }}

    .tf-user-meta {{
        min-width: 0;
        flex: 1;
    }}

    .tf-user-nick {{
        color: var(--tf-text);
        font-size: 0.98rem;
        font-weight: 600;
        line-height: 1.15;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }}

    .tf-user-email {{
        color: var(--tf-muted);
        font-size: 0.78rem;
        line-height: 1.2;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }}

    @media (max-width: 640px) {{
        .stApp .st-key-tf_auth_hero_panel {{
            padding: 1.1rem 1.05rem !important;
        }}

        .tf-auth-highlights {{
            display: none;
        }}

        .stApp .st-key-tf_auth_card {{
            padding: 1.05rem 0.98rem 0.98rem !important;
        }}
    }}

    .tf-sim-terminal-card {{
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-top: 2px solid var(--tf-accent);
        border-radius: 9px;
        padding: 1.05rem 1.2rem;
        box-shadow: var(--tf-shadow-card);
        height: 100%;
    }}

    .tf-sim-terminal-title {{
        margin: 0.18rem 0 0.45rem !important;
        font-size: 1.32rem !important;
        font-weight: 600 !important;
        color: var(--tf-text) !important;
    }}

    .tf-sim-terminal-body {{
        margin: 0 0 0.72rem !important;
        color: var(--tf-text-soft) !important;
        font-size: 0.96rem !important;
        line-height: 1.48 !important;
    }}

    .tf-sim-terminal-ping {{
        margin: 0 0 0.72rem;
        padding: 0.5rem 0.75rem;
        border-radius: 6px;
        border: 1px solid var(--tf-border-warm);
        background: rgba(180, 131, 90, 0.12);
        color: var(--tf-accent-bright);
        font-size: 0.9rem;
    }}

    .tf-sim-terminal-meta {{
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem 1rem;
        padding-top: 0.58rem;
        border-top: 1px solid var(--tf-border-subtle);
        font-size: 0.85rem;
        color: var(--tf-muted);
    }}

    .tf-sim-spec-list {{
        display: flex;
        flex-direction: column;
        gap: 0.32rem;
        padding-top: 0.45rem;
        border-top: 1px solid var(--tf-border-subtle);
    }}

    .tf-sim-spec-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.86rem;
        color: var(--tf-text-soft);
    }}

    .tf-mat-card {{
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-radius: 9px;
        padding: 0.92rem 1.05rem;
        margin-bottom: 0.45rem;
        box-shadow: var(--tf-shadow-card);
    }}

    .tf-mat-head {{
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 0.75rem;
        margin-bottom: 0.42rem;
    }}

    .tf-mat-name {{
        margin: 0.1rem 0 0.08rem !important;
        font-size: 1.18rem !important;
        font-weight: 600 !important;
        color: var(--tf-text) !important;
    }}

    .tf-mat-formula {{
        font-family: var(--tf-font-mono) !important;
        font-size: 0.82rem;
        color: var(--tf-accent-bright);
    }}

    .tf-mat-stock-pill {{
        text-align: right;
        padding: 0.3rem 0.62rem;
        border-radius: 6px;
        background: var(--tf-panel-muted);
        border: 1px solid var(--tf-border-warm);
        flex-shrink: 0;
    }}

    .tf-mat-stock-pill span {{
        display: block;
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--tf-muted);
    }}

    .tf-mat-stock-pill strong {{
        font-family: var(--tf-font-mono) !important;
        font-size: 0.88rem;
        color: var(--tf-text);
    }}

    .tf-mat-desc {{
        margin: 0 0 0.52rem !important;
        font-size: 0.92rem !important;
        color: var(--tf-text-soft) !important;
        line-height: 1.42 !important;
    }}

    .tf-mat-prop-grid {{
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 0.28rem 0.65rem;
        padding: 0.48rem 0;
        border-top: 1px solid var(--tf-border-subtle);
        border-bottom: 1px solid var(--tf-border-subtle);
        margin-bottom: 0.48rem;
        font-size: 0.84rem;
    }}

    .tf-mat-prop-grid div {{
        display: flex;
        justify-content: space-between;
        gap: 0.4rem;
    }}

    .tf-mat-prop-grid span {{
        color: var(--tf-muted);
    }}

    .tf-mat-comp,
    .tf-mat-prov {{
        font-size: 0.82rem;
        line-height: 1.38;
        color: var(--tf-muted);
        margin-top: 0.22rem;
    }}

    .tf-stage-grid {{
        display: grid;
        grid-template-columns: repeat(5, minmax(0, 1fr));
        gap: 0.55rem;
        margin: 0.65rem 0 0.85rem;
    }}

    @media (max-width: 820px) {{
        .tf-stage-grid {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }}
    }}

    .tf-stage-pill {{
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-radius: 8px;
        padding: 0.58rem 0.72rem;
        transition: border-color 160ms ease, background-color 160ms ease;
    }}

    .tf-stage-pill.active {{
        background: var(--tf-panel-muted);
        border-color: var(--tf-accent-bright);
        box-shadow: inset 0 2px 0 var(--tf-accent-bright);
    }}

    .tf-stage-pill.completed {{
        border-color: rgba(114, 186, 128, 0.52);
    }}

    .tf-stage-pill-top {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 0.35rem;
        font-family: var(--tf-font-mono) !important;
        font-size: 0.72rem;
        color: var(--tf-muted);
        margin-bottom: 0.22rem;
    }}

    .tf-stage-pill.active .tf-stage-pill-top {{
        color: var(--tf-accent-bright);
        font-weight: 700;
    }}

    .tf-stage-pill-title {{
        font-size: 0.92rem;
        font-weight: 600;
        color: var(--tf-text);
        line-height: 1.25;
    }}

    .tf-stage-pill-state {{
        font-size: 0.76rem;
        color: var(--tf-muted);
        margin-top: 0.16rem;
    }}

    .tf-sim-terminal-card code,
    .tf-mat-card code,
    .tf-discovery-card code,
    .tf-specimen-card code,
    .stApp [data-testid="stExpander"] code,
    .stApp [data-testid="stMarkdownContainer"] code {{
        background: var(--tf-panel-muted) !important;
        color: var(--tf-accent-bright) !important;
        border: 1px solid var(--tf-border-subtle) !important;
        border-radius: 4px;
        padding: 0.12rem 0.42rem;
        font-family: var(--tf-font-mono) !important;
        font-size: 0.80rem;
    }}

    @keyframes tfSpecimenReveal {{
        from {{
            opacity: 0;
            transform: translateY(6px);
        }}
        to {{
            opacity: 1;
            transform: translateY(0);
        }}
    }}

    @keyframes tfSecretSealShimmer {{
        0%, 100% {{
            box-shadow: 0 0 0 1px rgba(230, 207, 152, 0.36), 0 10px 26px rgba(0, 0, 0, 0.16);
        }}
        50% {{
            box-shadow: 0 0 0 2px rgba(230, 207, 152, 0.65), 0 12px 30px rgba(230, 207, 152, 0.14);
        }}
    }}

    .tf-discovery-card,
    .tf-specimen-card {{
        background: var(--tf-panel);
        border: 1px solid var(--tf-specimen-accent, var(--tf-border-warm));
        border-left: 4px solid var(--tf-specimen-accent, var(--tf-accent));
        border-radius: 9px;
        padding: 0.95rem 1.12rem;
        margin: 0.65rem 0 0.75rem;
        box-shadow: var(--tf-shadow-card);
    }}

    .tf-discovery-card {{
        animation: tfSpecimenReveal 360ms ease-out both;
    }}

    .tf-discovery-card.secret-reveal {{
        border-width: 1px 1px 1px 4px;
        animation: tfSpecimenReveal 420ms ease-out both, tfSecretSealShimmer 3.2s ease-in-out infinite;
    }}

    .tf-specimen-head {{
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 0.75rem;
        margin-bottom: 0.45rem;
    }}

    .tf-rarity-badge {{
        display: inline-block;
        padding: 0.18rem 0.62rem;
        border-radius: 999px;
        font-family: var(--tf-font-mono) !important;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        white-space: nowrap;
        flex-shrink: 0;
    }}

    .tf-secret-seal-strip {{
        padding: 0.28rem 0.62rem;
        border-radius: 5px;
        background: rgba(230, 207, 152, 0.14);
        border: 1px solid rgba(230, 207, 152, 0.45);
        font-family: var(--tf-font-mono) !important;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        color: var(--tf-text);
        margin-bottom: 0.52rem;
    }}

    /* New Overview Photographic Hero (2001x786 companion asset + 40-45% local scrim, cross-version safe) */
    .stApp .st-key-tf_ov_hero,
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-hero-sentinel),
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-sentinel) {{
        position: relative !important;
        overflow: hidden !important;
        border-radius: 10px !important;
        border: 1px solid var(--tf-border-subtle) !important;
        background: var(--tf-panel) !important;
        min-height: 360px !important;
        aspect-ratio: 2001 / 786 !important;
        padding: 2.25rem 2.75rem !important;
        margin-bottom: 1.35rem !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
        align-items: flex-start !important;
        gap: 1.05rem !important;
        box-shadow: var(--tf-shadow-card) !important;
        animation: tfPageEnter 360ms cubic-bezier(0.22, 1, 0.36, 1) both;
    }}

    .stApp .st-key-tf_ov_hero > [data-testid="stLayoutWrapper"]:has(.st-key-tf_ov_hero_actions),
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-sentinel) > [data-testid="stLayoutWrapper"]:has(.tf-ov-hero-actions-sentinel) {{
        align-self: flex-start !important;
        width: 100% !important;
        max-width: 48% !important;
        z-index: 2 !important;
    }}

    .stApp .st-key-tf_ov_hero > [data-testid="stElementContainer"]:has(.tf-ov-hero-sentinel),
    .stApp .st-key-tf_ov_hero > .element-container:has(.tf-ov-hero-sentinel),
    .stApp [data-testid="stElementContainer"]:has(.tf-ov-hero-sentinel),
    .stApp .element-container:has(.tf-ov-hero-sentinel),
    .stApp [data-testid="stElementContainer"]:has(.tf-ov-hero-actions-sentinel),
    .stApp .element-container:has(.tf-ov-hero-actions-sentinel) {{
        display: none !important;
    }}

    .stApp .st-key-tf_ov_hero > [data-testid="stElementContainer"]:has(.tf-ov-hero-photo),
    .stApp .st-key-tf_ov_hero > .element-container:has(.tf-ov-hero-photo),
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-hero-sentinel) > .element-container:has(.tf-ov-hero-photo),
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-sentinel) > [data-testid="stElementContainer"]:has(.tf-ov-hero-photo) {{
        position: absolute !important;
        inset: 0 !important;
        z-index: 0 !important;
        width: 100% !important;
        height: 100% !important;
        margin: 0 !important;
        padding: 0 !important;
        pointer-events: none !important;
    }}

    .stApp .st-key-tf_ov_hero > [data-testid="stElementContainer"]:has(.tf-ov-hero-photo) > div,
    .stApp .st-key-tf_ov_hero > [data-testid="stElementContainer"]:has(.tf-ov-hero-photo) [data-testid="stMarkdownContainer"],
    .stApp .st-key-tf_ov_hero > .element-container:has(.tf-ov-hero-photo) > div,
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-hero-sentinel) > .element-container:has(.tf-ov-hero-photo) > div,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-sentinel) > [data-testid="stElementContainer"]:has(.tf-ov-hero-photo) > div {{
        width: 100% !important;
        height: 100% !important;
        margin: 0 !important;
    }}

    .tf-ov-hero-photo {{
        position: relative;
        width: 100%;
        height: 100%;
        pointer-events: none;
    }}

    .tf-ov-hero-photo img {{
        width: 100%;
        height: 100%;
        display: block;
        object-fit: cover;
        object-position: 70% 35%;
    }}

    .tf-ov-hero-photo::after {{
        content: "";
        position: absolute;
        inset: 0;
        background: {
            "linear-gradient(90deg, rgba(250, 246, 240, 0.96) 0%, rgba(250, 246, 240, 0.90) 36%, rgba(250, 246, 240, 0.42) 56%, rgba(250, 246, 240, 0.0) 76%)"
            if is_light
            else "linear-gradient(90deg, rgba(21, 20, 19, 0.95) 0%, rgba(21, 20, 19, 0.86) 36%, rgba(21, 20, 19, 0.34) 56%, rgba(21, 20, 19, 0.0) 76%)"
        };
    }}

    .stApp .st-key-tf_ov_hero > [data-testid="stElementContainer"]:has(.tf-ov-hero-copy),
    .stApp .st-key-tf_ov_hero > .element-container:has(.tf-ov-hero-copy),
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-hero-sentinel) > .element-container:has(.tf-ov-hero-copy),
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-sentinel) > [data-testid="stElementContainer"]:has(.tf-ov-hero-copy) {{
        position: relative !important;
        z-index: 2 !important;
        max-width: 44% !important;
    }}

    .tf-ov-hero-copy {{
        position: relative;
        z-index: 2;
        max-width: 100%;
    }}

    .tf-ov-hero-title {{
        margin: 0 0 0.55rem !important;
        font-family: var(--tf-font-serif) !important;
        font-weight: 600 !important;
        font-size: clamp(2.5rem, 4.1vw, 4rem) !important;
        line-height: 1.04 !important;
        letter-spacing: -0.02em;
        color: var(--tf-text) !important;
    }}

    .tf-ov-hero-lead {{
        margin: 0 !important;
        font-family: var(--tf-font-sans) !important;
        font-weight: 400;
        font-size: 1rem !important;
        line-height: 1.5 !important;
        color: var(--tf-text-soft) !important;
    }}

    .stApp .st-key-tf_ov_hero_actions,
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-hero-actions-sentinel),
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-actions-sentinel) {{
        position: relative !important;
        z-index: 2 !important;
        max-width: 100% !important;
        width: 100% !important;
        align-self: flex-start !important;
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: wrap !important;
        justify-content: flex-start !important;
        align-items: center !important;
        gap: 0.75rem 1.05rem !important;
    }}

    .stApp .st-key-tf_ov_hero_actions > [data-testid="stElementContainer"],
    .stApp .st-key-tf_ov_hero_actions > .element-container,
    .stApp .st-key-tf_ov_hero_actions [data-testid="stButton"],
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-hero-actions-sentinel) > .element-container,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-actions-sentinel) > [data-testid="stElementContainer"],
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-actions-sentinel) [data-testid="stButton"] {{
        width: auto !important;
        flex: 0 0 auto !important;
    }}

    .stApp .st-key-tf_ov_hero_actions .stButton button,
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-hero-actions-sentinel) .stButton button,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-actions-sentinel) .stButton button {{
        white-space: nowrap !important;
    }}

    .stApp .st-key-ov_open_sim3d_btn .stButton button,
    .stApp .st-key-ov_open_sim3d_btn .stButton button[data-testid="stBaseButton-secondary"],
    .stApp .st-key-ov_open_sim3d_btn .stButton button[data-testid="baseButton-secondary"],
    .stApp .st-key-tf_ov_hero_actions .stButton button[kind="secondary"],
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-hero-actions-sentinel) .stButton button[kind="secondary"],
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-actions-sentinel) .stButton button[kind="secondary"],
    .stApp .st-key-ov_open_sim3d_btn button {{
        background: transparent !important;
        border: none !important;
        padding: 0.35rem 0.2rem !important;
        min-height: 2.2rem !important;
        color: var(--tf-accent-bright) !important;
        font-family: var(--tf-font-sans) !important;
        font-weight: 600 !important;
        font-size: 0.98rem !important;
        box-shadow: none !important;
        border-bottom: 1px solid transparent !important;
        border-radius: 2px !important;
    }}

    .stApp .st-key-ov_open_sim3d_btn .stButton button p,
    .stApp .st-key-ov_open_sim3d_btn .stButton button[data-testid="stBaseButton-secondary"] p,
    .stApp .st-key-ov_open_sim3d_btn .stButton button[data-testid="baseButton-secondary"] p,
    .stApp .st-key-tf_ov_hero_actions .stButton button[kind="secondary"] p,
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-hero-actions-sentinel) .stButton button[kind="secondary"] p,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-actions-sentinel) .stButton button[kind="secondary"] p,
    .stApp .st-key-ov_open_sim3d_btn button p {{
        color: var(--tf-accent-bright) !important;
        -webkit-text-fill-color: var(--tf-accent-bright) !important;
        font-family: var(--tf-font-sans) !important;
        font-weight: 600 !important;
    }}

    .stApp .st-key-ov_open_sim3d_btn .stButton button:hover,
    .stApp .st-key-ov_open_sim3d_btn .stButton button[data-testid="stBaseButton-secondary"]:hover,
    .stApp .st-key-ov_open_sim3d_btn .stButton button[data-testid="baseButton-secondary"]:hover,
    .stApp .st-key-tf_ov_hero_actions .stButton button[kind="secondary"]:hover,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-actions-sentinel) .stButton button[kind="secondary"]:hover,
    .stApp .st-key-ov_open_sim3d_btn button:hover {{
        background: transparent !important;
        border-color: transparent !important;
        border-bottom-color: var(--tf-accent-bright) !important;
    }}

    /* Overview 4-Destination Boxed Cards Grid */
    .stApp [class*="st-key-tf_ov_link_row_"],
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-link-sentinel),
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-link-sentinel) {{
        display: flex !important;
        flex-direction: row !important;
        justify-content: space-between !important;
        align-items: center !important;
        gap: 0.85rem !important;
        min-height: 5.4rem !important;
        padding: 0.95rem 1.05rem !important;
        background: var(--tf-panel) !important;
        border: 1px solid var(--tf-border-subtle) !important;
        border-top: 2px solid var(--tf-border-warm) !important;
        border-radius: 8px !important;
        margin-bottom: 0.72rem !important;
        box-shadow: var(--tf-shadow-card) !important;
        transition: border-color 160ms ease, background-color 160ms ease !important;
    }}

    .stApp [data-testid="stElementContainer"]:has(.tf-ov-link-sentinel),
    .stApp .element-container:has(.tf-ov-link-sentinel) {{
        display: none !important;
    }}

    .stApp [class*="st-key-tf_ov_link_row_"]:hover,
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-link-sentinel):hover,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-link-sentinel):hover {{
        border-color: var(--tf-border-warm) !important;
        border-top-color: var(--tf-accent-bright) !important;
        background: var(--tf-panel-alt) !important;
    }}

    .stApp [class*="st-key-tf_ov_link_row_"] > [data-testid="stElementContainer"]:has(.tf-ov-link-copy),
    .stApp [class*="st-key-tf_ov_link_row_"] > .element-container:has(.tf-ov-link-copy),
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-link-sentinel) > .element-container:has(.tf-ov-link-copy),
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-link-sentinel) > [data-testid="stElementContainer"]:has(.tf-ov-link-copy) {{
        flex: 1 1 auto !important;
        min-width: 0 !important;
        width: auto !important;
    }}

    .stApp [class*="st-key-tf_ov_link_row_"] > [data-testid="stElementContainer"]:has(button),
    .stApp [class*="st-key-tf_ov_link_row_"] > .element-container:has(button),
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-link-sentinel) > .element-container:has(button),
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-link-sentinel) > [data-testid="stElementContainer"]:has(button) {{
        flex: 0 0 auto !important;
        width: auto !important;
    }}

    .stApp [class*="st-key-tf_ov_link_row_"] .stButton button,
    .stApp [class*="st-key-tf_ov_link_row_"] .stButton button[data-testid="stBaseButton-secondary"],
    .stApp [class*="st-key-tf_ov_link_row_"] .stButton button[data-testid="baseButton-secondary"],
    .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-link-sentinel) .stButton button,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-link-sentinel) .stButton button {{
        min-width: 2.35rem !important;
        min-height: 2.35rem !important;
        padding: 0.25rem 0.65rem !important;
        border-radius: 6px !important;
        font-family: var(--tf-font-sans) !important;
        font-weight: 600 !important;
        color: {btn_text} !important;
        background: {btn_bg} !important;
        border: 1px solid {btn_border} !important;
    }}

    .stApp [class*="st-key-tf_ov_link_row_"] .stButton button p,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-link-sentinel) .stButton button p {{
        color: {btn_text} !important;
        -webkit-text-fill-color: {btn_text} !important;
    }}

    .stApp [class*="st-key-tf_ov_link_row_"] .stButton button:hover,
    .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-link-sentinel) .stButton button:hover {{
        background: {btn_hover_bg} !important;
        border-color: var(--tf-accent) !important;
    }}

    .tf-ov-link-card {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 1rem;
        padding: 0.85rem 1.05rem;
        background: var(--tf-panel);
        border: 1px solid var(--tf-border-subtle);
        border-radius: 8px;
        margin-bottom: 0.35rem;
    }}

    .tf-ov-link-title {{
        font-family: var(--tf-font-sans) !important;
        font-size: 1.04rem;
        font-weight: 600;
        color: var(--tf-text);
        line-height: 1.3;
    }}

    .tf-ov-link-desc {{
        font-family: var(--tf-font-sans) !important;
        font-size: 0.94rem;
        color: var(--tf-muted);
        line-height: 1.42;
        margin-top: 0.16rem;
    }}

    /* Workspace Inline Sub-Module Selector (Desktop Links vs Mobile Module Dropdown) */
    .stApp .st-key-tf_subnav_calc_desktop,
    .stApp .st-key-tf_subnav_sim3d_desktop {{
        border-bottom: 1px solid var(--tf-border-subtle);
        margin-bottom: 1.05rem;
        padding-bottom: 0.25rem;
    }}

    .stApp .st-key-tf_subnav_calc_desktop .stButton button,
    .stApp .st-key-tf_subnav_calc_desktop .stButton button[data-testid="stBaseButton-secondary"],
    .stApp .st-key-tf_subnav_sim3d_desktop .stButton button,
    .stApp .st-key-tf_subnav_sim3d_desktop .stButton button[data-testid="stBaseButton-secondary"] {{
        background: transparent !important;
        border: none !important;
        border-bottom: 2px solid transparent !important;
        border-radius: 0 !important;
        padding: 0.42rem 0.5rem !important;
        min-height: 2.1rem !important;
        font-family: var(--tf-font-sans) !important;
        font-size: 0.96rem !important;
        font-weight: 600 !important;
        color: var(--tf-muted) !important;
        white-space: nowrap !important;
        box-shadow: none !important;
    }}

    .stApp .st-key-tf_subnav_calc_desktop .stButton button[data-testid="stBaseButton-secondary"] p,
    .stApp .st-key-tf_subnav_sim3d_desktop .stButton button[data-testid="stBaseButton-secondary"] p {{
        color: var(--tf-muted) !important;
        -webkit-text-fill-color: var(--tf-muted) !important;
    }}

    .stApp .st-key-tf_subnav_calc_desktop .stButton button:hover,
    .stApp .st-key-tf_subnav_calc_desktop .stButton button[data-testid="stBaseButton-secondary"]:hover,
    .stApp .st-key-tf_subnav_sim3d_desktop .stButton button:hover,
    .stApp .st-key-tf_subnav_sim3d_desktop .stButton button[data-testid="stBaseButton-secondary"]:hover {{
        background: transparent !important;
        border-color: transparent !important;
        color: var(--tf-text) !important;
    }}

    .stApp .st-key-tf_subnav_calc_desktop .stButton button:hover p,
    .stApp .st-key-tf_subnav_sim3d_desktop .stButton button:hover p {{
        color: var(--tf-text) !important;
        -webkit-text-fill-color: var(--tf-text) !important;
    }}

    .stApp .st-key-tf_subnav_calc_desktop .stButton button[kind="primary"],
    .stApp .st-key-tf_subnav_calc_desktop .stButton button[data-testid="stBaseButton-primary"],
    .stApp .st-key-tf_subnav_sim3d_desktop .stButton button[kind="primary"],
    .stApp .st-key-tf_subnav_sim3d_desktop .stButton button[data-testid="stBaseButton-primary"] {{
        background: transparent !important;
        border: none !important;
        border-bottom: 2px solid var(--tf-accent-bright) !important;
        color: var(--tf-text) !important;
    }}

    .stApp .st-key-tf_subnav_calc_desktop .stButton button[kind="primary"] p,
    .stApp .st-key-tf_subnav_calc_desktop .stButton button[data-testid="stBaseButton-primary"] p,
    .stApp .st-key-tf_subnav_sim3d_desktop .stButton button[kind="primary"] p,
    .stApp .st-key-tf_subnav_sim3d_desktop .stButton button[data-testid="stBaseButton-primary"] p {{
        color: var(--tf-text) !important;
        -webkit-text-fill-color: var(--tf-text) !important;
        font-weight: 600 !important;
    }}

    /* Use the module picker when six calculation tabs no longer fit. */
    @media (max-width: 1279px) {{
        .stApp .st-key-tf_subnav_calc_desktop {{ display: none !important; }}
    }}
    @media (min-width: 1280px) {{
        .stApp .st-key-tf_subnav_calc_mobile {{ display: none !important; }}
    }}
    @media (min-width: 769px) {{
        .stApp .st-key-tf_subnav_sim3d_mobile {{
            display: none !important;
        }}
    }}

    @media (max-width: 768px) {{
        .stApp .st-key-tf_subnav_sim3d_desktop {{
            display: none !important;
        }}

        .stApp .st-key-tf_ov_hero,
        .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-hero-sentinel),
        .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-sentinel) {{
            aspect-ratio: auto !important;
            min-height: 0 !important;
            height: auto !important;
            justify-content: flex-start !important;
            padding: 1.25rem 0.95rem 1.1rem !important;
        }}

        .stApp .st-key-tf_ov_hero > [data-testid="stElementContainer"]:has(.tf-ov-hero-copy),
        .stApp .st-key-tf_ov_hero > .element-container:has(.tf-ov-hero-copy),
        .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-hero-sentinel) > .element-container:has(.tf-ov-hero-copy),
        .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-sentinel) > [data-testid="stElementContainer"]:has(.tf-ov-hero-copy) {{
            max-width: 100% !important;
            width: 100% !important;
        }}

        .tf-ov-hero-copy {{
            max-width: 100% !important;
        }}

        .tf-ov-hero-title {{
            font-size: clamp(2.05rem, 8.8vw, 2.5rem) !important;
        }}

        .stApp .st-key-tf_ov_hero > [data-testid="stLayoutWrapper"]:has(.st-key-tf_ov_hero_actions),
        .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-hero-sentinel) > [data-testid="stLayoutWrapper"]:has(.tf-ov-hero-actions-sentinel),
        .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-sentinel) > [data-testid="stLayoutWrapper"]:has(.tf-ov-hero-actions-sentinel),
        .stApp .st-key-tf_ov_hero_actions,
        .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-hero-actions-sentinel),
        .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-actions-sentinel) {{
            max-width: 100% !important;
            width: 100% !important;
        }}

        .stApp .st-key-tf_ov_hero > [data-testid="stElementContainer"]:has(.tf-ov-hero-photo),
        .stApp .st-key-tf_ov_hero > .element-container:has(.tf-ov-hero-photo),
        .stApp [data-testid="stVerticalBlock"]:has(> .element-container .tf-ov-hero-sentinel) > .element-container:has(.tf-ov-hero-photo),
        .stApp [data-testid="stVerticalBlock"]:has(> [data-testid="stElementContainer"] .tf-ov-hero-sentinel) > [data-testid="stElementContainer"]:has(.tf-ov-hero-photo) {{
            position: relative !important;
            inset: auto !important;
            z-index: 1 !important;
            width: 100% !important;
            max-width: 100% !important;
            height: auto !important;
            margin: 0.35rem 0 0 !important;
            aspect-ratio: 16 / 9 !important;
        }}

        .tf-ov-hero-photo {{
            position: relative !important;
            width: 100% !important;
            height: 100% !important;
            border-radius: 6px !important;
            overflow: hidden !important;
        }}

        .tf-ov-hero-photo img {{
            object-position: 62% 20% !important;
        }}

        .tf-ov-hero-photo::after {{
            display: none !important;
        }}
    }}

    @media (prefers-reduced-motion: reduce) {{
        *, *::before, *::after {{
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
            scroll-behavior: auto !important;
        }}
    }}
</style>
"""


THERMOFORGE_WORKSTATION_CSS = get_workstation_css("dark")

"""Founder profile page for ThermoForge V1."""

from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

_FOUNDER_ASSET_CANDIDATES = (
    Path(__file__).resolve().parents[2] / "assets" / "founder" / "founder_portrait.jpeg",
    Path(__file__).resolve().parents[2] / "assets" / "founder" / "CEO.jpeg",
)


def _render_html(html_str: str) -> None:
    cleaned = "\n".join(line.strip() for line in html_str.strip().splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def _load_portrait_data_uri() -> str | None:
    for candidate in _FOUNDER_ASSET_CANDIDATES:
        if candidate.is_file():
            raw = candidate.read_bytes()
            encoded = base64.b64encode(raw).decode("ascii")
            return f"data:image/jpeg;base64,{encoded}"
    return None


def render_founder_page(page_header_fn) -> None:
    """Render the dedicated Founder profile page in Garamond editorial styling."""
    page_header_fn(
        "Authorship & Engineering Direction",
        "Founder of ThermoForge",
        "The metallurgical engineering background and computational philosophy guiding ThermoForge.",
        badge="FOUNDER PROFILE",
    )

    portrait_uri = _load_portrait_data_uri()
    if portrait_uri is not None:
        portrait_block = f"""
        <div class="tf-founder-frame">
            <img
                class="tf-founder-photo"
                src="{portrait_uri}"
                alt="Portrait of Fatur Humaidy Aprianto, Founder of ThermoForge"
            />
            <div class="tf-founder-caption">
                Fatur Humaidy Aprianto · Universitas Sultan Ageng Tirtayasa
            </div>
        </div>
        """
    else:
        portrait_block = """
        <div class="tf-founder-frame">
            <div style="padding: 2.2rem 1.2rem; text-align: center; color: var(--tf-muted); border: 1px dashed var(--tf-border); border-radius: 4px;">
                Founder portrait asset not found in workspace (expected assets/founder/founder_portrait.jpeg).
            </div>
        </div>
        """

    _render_html(
        f"""
        <div class="tf-founder-shell">
            <div>
                {portrait_block}
            </div>
            <div>
                <div class="tf-founder-role">Founder, CEO, CFO &amp; CMO of ThermoForge</div>
                <h2 class="tf-founder-name">Fatur Humaidy Aprianto</h2>
                <div class="tf-founder-affil">
                    Department of Metallurgical Engineering · Universitas Sultan Ageng Tirtayasa
                </div>
                <div class="tf-founder-bio">
                    <p>
                        Fatur Humaidy Aprianto is a Metallurgical Engineering student at Universitas Sultan Ageng Tirtayasa
                        with a dedicated focus on engineering computation, classical and metallurgical thermodynamics,
                        scientific programming, and domain-specific software design.
                    </p>
                    <p>
                        Through ThermoForge, he aims to bridge foundational engineering principles with deterministic
                        calculators, modular simulation frameworks, and interactive process visualization so complex
                        thermal and metallurgical relationships remain inspectable rather than hidden behind black boxes.
                    </p>
                    <p>
                        ThermoForge represents a continuing initiative to unite disciplined metallurgical domain knowledge
                        with software engineering, prioritizing dimensional consistency, traceable reference data,
                        and honest model assumptions in every computational tool.
                    </p>
                </div>
                <div class="tf-founder-quote">
                    "Engineering software earns trust when equations remain visible, assumptions are stated plainly,
                    and numerical models respect both physical bounds and verified thermochemical data."
                </div>
            </div>
        </div>
        """
    )

    st.markdown("<br>", unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        _render_html(
            """
            <div class="tf-card" style="min-height: 175px; border-top-color: var(--tf-accent);">
                <div>
                    <div class="tf-card-tag">Discipline · Metallurgy</div>
                    <h3>Thermodynamic Foundation</h3>
                    <p>
                        Grounded in metallurgical balances, phase stability, gas laws, and NIST-JANAF SRD 13
                        reference tables for ironmaking reactions.
                    </p>
                </div>
                <div class="tf-card-meta">
                    <div>Academic Focus<strong>Metallurgical Eng.</strong></div>
                </div>
            </div>
            """
        )
    with c2:
        _render_html(
            """
            <div class="tf-card" style="min-height: 175px; border-top-color: var(--tf-amber);">
                <div>
                    <div class="tf-card-tag">Discipline · Computation</div>
                    <h3>Deterministic Architecture</h3>
                    <p>
                        Separates calculation logic from UI state through typed models, equipment registries,
                        unit-checked equations, and repeatable automated test verification.
                    </p>
                </div>
                <div class="tf-card-meta">
                    <div>Architecture<strong>Modular Python</strong></div>
                </div>
            </div>
            """
        )
    with c3:
        _render_html(
            """
            <div class="tf-card" style="min-height: 175px; border-top-color: var(--tf-cobalt);">
                <div>
                    <div class="tf-card-tag">Discipline · Visual Clarity</div>
                    <h3>Interactive Learning Tools</h3>
                    <p>
                        Combines Plotly state-path diagnostics and interactive Three.js 3D cutaway models with explicit
                        disclosures separating conceptual visuals from physical solvers.
                    </p>
                </div>
                <div class="tf-card-meta">
                    <div>Visualization<strong>Plotly + Three.js</strong></div>
                </div>
            </div>
            """
        )

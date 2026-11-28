"""Reusable worked step-by-step student walkthrough renderer with stacked fraction equations."""

from __future__ import annotations

from html import escape
from typing import Sequence

import streamlit as st


def frac(
    numerator: str,
    denominator: str,
    *,
    raw_html: bool = False,
    small: bool = False,
) -> str:
    """Build a vertical mathematical fraction with a horizontal bar (vinculum)."""
    num = numerator if raw_html else escape(str(numerator))
    den = denominator if raw_html else escape(str(denominator))
    cls = "tf-frac tf-frac-sm" if small else "tf-frac"
    return (
        f'<span class="{cls}">'
        f'<span class="tf-frac-num">{num}</span>'
        f'<span class="tf-frac-den">{den}</span>'
        "</span>"
    )


def ufrac(numerator: str, denominator: str) -> str:
    """Compact vertical fraction for inline compound engineering units inside equations/prose."""
    return frac(numerator, denominator, small=True)


def render_solution_steps(
    title: str,
    steps: Sequence[dict[str, str]],
    *,
    takeaway: str = "",
    takeaway_html: str = "",
) -> None:
    """Render structured undergraduate-friendly calculation steps below a solver output."""
    if not steps:
        return

    cards_html: list[str] = []
    for idx, item in enumerate(steps, start=1):
        step_num = escape(str(item.get("step", idx)))
        step_title = escape(str(item.get("title", "")))
        formula_html_val = item.get("formula_html")
        formula_raw = str(item.get("formula", ""))
        if formula_html_val:
            formula_block = f'<div class="tf-step-formula tf-mono">{formula_html_val}</div>'
        elif formula_raw:
            formula_block = f'<div class="tf-step-formula tf-mono">{escape(formula_raw)}</div>'
        else:
            formula_block = ""

        detail_html_val = item.get("detail_html")
        detail_raw = str(item.get("detail", ""))
        detail_inner = detail_html_val if detail_html_val else escape(detail_raw)

        cards_html.append(
            f"""
            <div class="tf-step-row">
                <div class="tf-step-num">{step_num}</div>
                <div class="tf-step-body">
                    <div class="tf-step-title">{step_title}</div>
                    {formula_block}
                    <div class="tf-step-detail">{detail_inner}</div>
                </div>
            </div>
            """
        )

    if takeaway_html:
        takeaway_block = (
            f'<div class="tf-step-takeaway"><strong>Physical Takeaway:</strong> {takeaway_html}</div>'
        )
    elif takeaway:
        takeaway_block = (
            f'<div class="tf-step-takeaway"><strong>Physical Takeaway:</strong> {escape(takeaway)}</div>'
        )
    else:
        takeaway_block = ""

    block = f"""
    <div class="tf-steps-card">
        <div class="tf-steps-header">
            <span>{escape(title)}</span>
            <span class="tf-steps-sub">Worked Engineering Walkthrough</span>
        </div>
        {"".join(cards_html)}
        {takeaway_block}
    </div>
    """
    cleaned = "\n".join(line.strip() for line in block.strip().splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)

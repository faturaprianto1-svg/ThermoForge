"""ThermoForge Lab. Only static component code and account context cross the wire."""

from __future__ import annotations

import json
from base64 import b64encode
from hashlib import sha256
from pathlib import Path

import streamlit as st

CLOUD_ENABLED = True
_HERE = Path(__file__).parent
_ASSETS = _HERE.parents[2] / "assets" / "visuals" / "lab"


def _source(name: str) -> str:
    source = (_HERE / name).read_text(encoding="utf-8")
    # Streamlit ships a single inline ES module. Resolve the engine's
    # local dependency here while keeping normal imports for Node tests.
    for dependency in {
        "specialties.mjs": ("engineering",),
        "evidence.mjs": ("engineering",),
        "support.mjs": ("engineering",),
        "common.mjs": ("engineering",),
        "processCatalog.mjs": ("specialties", "evidence", "support", "common"),
        "analysis.mjs": ("experiments",),
        "experiments.mjs": ("processCatalog", "engineering", "support"),
    }.get(name, ()):
        first, _, body = source.partition(f'from "./{dependency}.mjs";')
        if not first.startswith("import {") or not body:
            raise ValueError(f"Expected the {dependency} import in {name}")
        source = body.lstrip()
    return source


def storage_namespace(email: str) -> str:
    """Partition browser-local projects without putting the email in storage keys."""
    return sha256(email.strip().casefold().encode()).hexdigest()


# Streamlit loads one ES module. The calculation and import modules are also
# independently executable under Node, without the DOM or a bundler.
_images = {
    name: b64encode((_ASSETS / f"{name}.webp").read_bytes()).decode("ascii")
    for name in (
        "values", "civic", "ethics", "stewardship", "outreach", "activity",
        "convert", "calculus", "regression", "work", "gas", "calorimetry",
        "drawing", "symbols", "glossary", "references", "figures", "fieldbook",
        "water", "pitting", "fractions", "selectivity",
        "sharing", "diversity", "wear", "marine",
        "alloy", "critical", "powder", "scale", "battery", "engine",
        "resistivity", "magnetic", "composite", "ceramic", "creep", "xbar",
        "logo", "sieve", "gold", "grade", "corrosion", "tensile",
        "leach", "electro", "phase", "heat", "vickers",
        "stats", "calibration", "kinetics", "arrhenius",
        "plant", "furnace", "thermo", "coal", "flow", "thermal", "control", "compute",
        "casting", "forming", "welding", "coating", "inspection", "fracture",
        "sampling", "mineralogy", "footprint", "recycle", "finance", "safety",
    )
}
_catalog = json.loads(_source("courses.json"))
_SCRIPT = "\n".join(
    _source(name)
    for name in (
        "engineering.mjs", "specialties.mjs", "evidence.mjs", "support.mjs",
        "common.mjs", "processCatalog.mjs",
        "experiments.mjs", "analysis.mjs", "imports.mjs",
        "directory.mjs", "cloud.mjs", "workspace.mjs",
    )
)
_workspace = st.components.v2.component(
    "thermoforge_lab_cloud",
    html=_source("lab.html"),
    css=_source("lab.css"),
    js=_SCRIPT,
)


def render_lab(*, email: str, theme: str, cloud: dict | None = None, entry: dict | None = None) -> None:
    """Use the verified account for the cloud workspace and legacy browser import."""
    if not email.strip():
        st.error("Sign in to access ThermoForge Lab.")
        return
    account = storage_namespace(email)
    _workspace(
        key=f"lab_{account}",
        data={
            "account": account,
            "dark": theme == "dark",
            "images": _images,
            "catalog": _catalog,
            "entry": entry,
            "cloud": cloud,
        },
    )

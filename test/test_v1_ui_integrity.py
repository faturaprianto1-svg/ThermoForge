"""Regression checks for ThermoForge V1 editorial styling, founder assets, and 3D stage metadata."""

from pathlib import Path
import py_compile
import re

from app.main import _load_visual_asset_uri, get_simulation_catalog
from app.studios.founder_page import _load_portrait_data_uri
from app.ui.theme import (
    THERMOFORGE_SERIF_STACK,
    THERMOFORGE_WORKSTATION_CSS,
    get_workstation_css,
)
from app.visualizations.blast_furnace_3d import BLAST_FURNACE_HTML
from thermoforge.core.units import convert_temperature_difference


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_editorial_garamond_theme_and_no_em_dash():
    assert "STIX Two Text" in THERMOFORGE_SERIF_STACK
    assert "Source Sans 3" in THERMOFORGE_WORKSTATION_CSS
    assert "tabular-nums" in THERMOFORGE_WORKSTATION_CSS
    assert "prefers-reduced-motion" in THERMOFORGE_WORKSTATION_CSS
    assert "\u2014" not in THERMOFORGE_WORKSTATION_CSS


def test_active_source_and_docs_contain_no_em_dash():
    checked_files = [
        PROJECT_ROOT / "app" / "main.py",
        PROJECT_ROOT / "app" / "ui" / "auth_page.py",
        PROJECT_ROOT / "app" / "ui" / "theme.py",
        PROJECT_ROOT / "app" / "studios" / "founder_page.py",
        PROJECT_ROOT / "app" / "studios" / "pv_visualizer_page.py",
        PROJECT_ROOT / "app" / "studios" / "blast_furnace_research_page.py",
        PROJECT_ROOT / "app" / "studios" / "blast_furnace_studio_page.py",
        PROJECT_ROOT / "app" / "studios" / "sankey_builder.py",
        PROJECT_ROOT / "app" / "studios" / "solution_steps.py",
        PROJECT_ROOT / "app" / "visualizations" / "blast_furnace_3d.py",
        PROJECT_ROOT / "app" / "visualizations" / "blast_furnace_studio.py",
        PROJECT_ROOT / "app" / "visualizations" / "blast_furnace_world.py",
        PROJECT_ROOT / "thermoforge" / "game" / "__init__.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "__init__.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "world.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "researcher.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "materials.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "recipes.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "smelting.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "session.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "rarity.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "inventory.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "laboratory.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "archive.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "store.py",
        PROJECT_ROOT / "thermoforge" / "auth" / "__init__.py",
        PROJECT_ROOT / "thermoforge" / "auth" / "security.py",
        PROJECT_ROOT / "thermoforge" / "auth" / "session.py",
        PROJECT_ROOT / "thermoforge" / "auth" / "store.py",
        PROJECT_ROOT / "thermoforge" / "auth" / "validation.py",
        PROJECT_ROOT / "thermoforge" / "simulation" / "thermal_visualization.py",
        PROJECT_ROOT / "thermoforge" / "thermodynamics" / "furnace_balance.py",
        PROJECT_ROOT / "docs" / "12_BLAST_FURNACE_STUDIO.md",
        PROJECT_ROOT / "docs" / "13_THERMOFORGE_V1_ENHANCEMENTS.md",
        PROJECT_ROOT / "docs" / "14_SUPABASE_AUTH_SETUP.md",
        PROJECT_ROOT / "docs" / "15_BLAST_FURNACE_RESEARCH_SIMULATOR.md",
        *(PROJECT_ROOT / "app").rglob("*.mjs"),
        *(PROJECT_ROOT / "app" / "studios" / "lab").glob("*.html"),
        PROJECT_ROOT / "app" / "studios" / "lab" / "courses.json",
        PROJECT_ROOT / "app" / "studios" / "lab" / "lab.css",
        *(PROJECT_ROOT / "docs").glob("lab-*.md"),
    ]
    for path in checked_files:
        content = path.read_text(encoding="utf-8")
        assert not re.search(r"\u2014|\\u2014|&(?:mdash|#8212|#x2014);", content, re.I), path


def test_lab_copy_avoids_underscore_separators():
    # Match standalone separators, leaving identifiers, file names and subscripts intact.
    lab = PROJECT_ROOT / "app" / "studios" / "lab"
    for path in [*lab.glob("*.mjs"), lab / "courses.json", lab / "lab.html"]:
        assert not re.search(r"[ \t]+\\?_+[ \t]+", path.read_text(encoding="utf-8")), path


def test_founder_portrait_asset_present_and_loadable():
    portrait_uri = _load_portrait_data_uri()
    assert portrait_uri is not None
    assert portrait_uri.startswith("data:image/jpeg;base64,")


def test_blast_furnace_3d_contains_eight_conceptual_stages():
    expected_stages = [
        "1. Raw Material Charging",
        "2. Burden Descent",
        "3. Hot Blast Injection",
        "4. Gas Flow and Heat Exchange",
        "5. Reduction Zone",
        "6. Melting and Dripping",
        "7. Slag and Hot Metal Accumulation",
        "8. Tapping",
    ]
    for label in expected_stages:
        assert label in BLAST_FURNACE_HTML
    assert 'id="cutawayBtn"' in BLAST_FURNACE_HTML
    assert 'id="component-panel"' in BLAST_FURNACE_HTML
    assert 'id="stagePlayBtn"' in BLAST_FURNACE_HTML
    assert "Educational visualization only" in BLAST_FURNACE_HTML


def test_modified_python_modules_compile():
    py_files = [
        PROJECT_ROOT / "app" / "main.py",
        PROJECT_ROOT / "app" / "ui" / "auth_page.py",
        PROJECT_ROOT / "app" / "ui" / "theme.py",
        PROJECT_ROOT / "app" / "studios" / "founder_page.py",
        PROJECT_ROOT / "app" / "studios" / "pv_visualizer_page.py",
        PROJECT_ROOT / "app" / "studios" / "blast_furnace_research_page.py",
        PROJECT_ROOT / "app" / "studios" / "blast_furnace_studio_page.py",
        PROJECT_ROOT / "app" / "studios" / "sankey_builder.py",
        PROJECT_ROOT / "app" / "studios" / "solution_steps.py",
        PROJECT_ROOT / "app" / "visualizations" / "blast_furnace_3d.py",
        PROJECT_ROOT / "app" / "visualizations" / "blast_furnace_studio.py",
        PROJECT_ROOT / "app" / "visualizations" / "blast_furnace_world.py",
        PROJECT_ROOT / "thermoforge" / "game" / "__init__.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "__init__.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "world.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "researcher.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "materials.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "recipes.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "smelting.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "session.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "rarity.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "inventory.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "laboratory.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "archive.py",
        PROJECT_ROOT / "thermoforge" / "game" / "blast_furnace" / "store.py",
        PROJECT_ROOT / "thermoforge" / "auth" / "__init__.py",
        PROJECT_ROOT / "thermoforge" / "auth" / "security.py",
        PROJECT_ROOT / "thermoforge" / "auth" / "session.py",
        PROJECT_ROOT / "thermoforge" / "auth" / "store.py",
        PROJECT_ROOT / "thermoforge" / "auth" / "validation.py",
        PROJECT_ROOT / "thermoforge" / "simulation" / "thermal_visualization.py",
        PROJECT_ROOT / "thermoforge" / "thermodynamics" / "furnace_balance.py",
    ]
    for path in py_files:
        py_compile.compile(str(path), doraise=True)


def test_simulation_catalog_uses_valid_registry_api():
    registry = get_simulation_catalog()
    models = registry.list_all()
    model_ids = {m.model_id for m in models}
    assert "thermal_profile" in model_ids
    assert "lumped_heat_transfer" in model_ids
    assert "blast_furnace_reduction_equilibrium" in model_ids


def test_temperature_difference_mapping_support():
    assert convert_temperature_difference(10.0, "delta_degC", "delta_K") == 10.0
    assert abs(convert_temperature_difference(10.0, "delta_degC", "delta_degF") - 18.0) < 1e-9


def test_overview_visual_assets_and_surface_modes():
    hero_uri = _load_visual_asset_uri("blast_furnace_hero.jpg")
    overview_uri = _load_visual_asset_uri("thermoforge-overview-furnace.webp")
    logo_uri = _load_visual_asset_uri("thermoforge_logo.png")
    assert hero_uri is not None and hero_uri.startswith("data:image/jpeg;base64,")
    assert overview_uri is not None and overview_uri.startswith("data:image/webp;base64,")
    assert logo_uri is not None and logo_uri.startswith("data:image/png;base64,")

    main_src = (PROJECT_ROOT / "app" / "main.py").read_text(encoding="utf-8")
    assert 'page_icon="⚙️"' not in main_src
    assert "thermoforge_logo.png" in main_src
    assert "thermoforge-overview-furnace.webp" in main_src

    dark_css = get_workstation_css("dark")
    light_css = get_workstation_css("light")
    assert "STIX Two Text" in dark_css
    assert "Source Sans 3" in dark_css
    assert "STIX Two Text" in light_css
    assert "Source Sans 3" in light_css
    assert ".tf-frac" in dark_css
    assert "stExpandSidebarButton" in dark_css
    assert "tf_mobile_nav_bar" in dark_css
    assert "tf-auth-gate-root" in dark_css
    assert '[data-testid="stSidebar"][data-collapsed="true"]' in dark_css
    assert '[data-testid="stSidebar"][aria-expanded="false"]' in dark_css
    assert "@media (max-width: 640px)" in dark_css
    assert "tf-step-formula" in dark_css and "overflow-x: auto" in dark_css
    assert "\u2014" not in dark_css
    assert "\u2014" not in light_css


def test_topbar_stays_below_streamlit_sidebar_trigger():
    # The trigger is inside the header stacking context, even with its own high z-index.
    for mode in ("light", "dark"):
        css = get_workstation_css(mode)
        layers = re.findall(
            r"(?:\.tf-topbar-sentinel\)|:has\(> \.st-key-tf_topbar_container\))\s*"
            r"\{[^{}]*?z-index:\s*(\d+)",
            css,
        )
        assert len(layers) == 2
        assert all(int(layer) < 999990 for layer in layers)


def test_mobile_3d_studio_and_blast_furnace_controls():
    from app.visualizations.blast_furnace_studio import BLAST_FURNACE_STUDIO_TEMPLATE

    assert "computeStudioFov" in BLAST_FURNACE_STUDIO_TEMPLATE
    assert 'id="mobile-legend-toggle"' in BLAST_FURNACE_STUDIO_TEMPLATE
    assert "touch-action: none" in BLAST_FURNACE_STUDIO_TEMPLATE
    assert "computePortraitFov" in BLAST_FURNACE_HTML
    assert 'id="mobileInspectBtn"' in BLAST_FURNACE_HTML
    assert 'id="toggleComponentPanelBtn"' in BLAST_FURNACE_HTML


def test_stacked_fraction_and_thermal_chart_theme_and_apptest(tmp_path, monkeypatch):
    from streamlit.testing.v1 import AppTest
    from app.studios.solution_steps import frac, ufrac
    from thermoforge.simulation.thermal_profile import generate_thermal_profile
    from thermoforge.simulation.thermal_visualization import create_thermal_cycle_figure

    monkeypatch.setenv("THERMOFORGE_AUTH_DB_PATH", str(tmp_path / "ui_apptest.db"))
    monkeypatch.setenv("THERMOFORGE_RESEARCH_DB_PATH", str(tmp_path / "ui_research.db"))
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_KEY", raising=False)

    eq = frac("n · R · T", "V")
    assert "tf-frac-num" in eq and "tf-frac-den" in eq and " / " not in eq
    unit_eq = ufrac("J", "mol·K")
    assert "tf-frac-sm" in unit_eq

    prof = generate_thermal_profile()
    fig_light = create_thermal_cycle_figure(prof, target_temperature_c=800.0, theme_mode="light")
    assert fig_light.layout.paper_bgcolor == "#FAF6F0"

    at = AppTest.from_file(str(PROJECT_ROOT / "app" / "main.py"), default_timeout=25).run()
    assert len(at.exception) == 0
    assert at.session_state["auth_user"] is None

    # Weak password without symbol must stay blocked on Auth Gate
    at.text_input(key="auth_reg_email").input("tester@thermoforge.dev")
    at.text_input(key="auth_reg_nickname").input("MetalTester")
    at.text_input(key="auth_reg_password").input("Forge2026")
    at.text_input(key="auth_reg_confirm").input("Forge2026")
    at.button(key="auth_register_submit").click().run()
    assert len(at.exception) == 0
    assert at.session_state["auth_user"] is None
    assert len(at.error) >= 1

    # Valid password (>=8, letter + number + symbol) registers and enters ThermoForge
    at.text_input(key="auth_reg_password").input("Forge2026!")
    at.text_input(key="auth_reg_confirm").input("Forge2026!")
    at.button(key="auth_register_submit").click().run()
    assert len(at.exception) == 0
    assert at.session_state["auth_user"] is not None
    assert at.session_state["auth_user"]["nickname"] == "MetalTester"

    for nav_key in (
        "nav_calculation",
        "subnav_calc_unit-converter",
        "subnav_calc_ideal-gas-law",
        "subnav_calc_sensible-heat",
        "subnav_calc_simulation-lab",
        "subnav_calc_engineering-visualizer",
        "nav_simulation_3d",
        "subnav_sim3d_blast-furnace-studio",
        "subnav_sim3d_blast-furnace-3d",
        "bf3d_mode_classic",
        "bf3d_mode_simulator",
        "bf_sim_jump_zone_01_raw_material_yard",
        "bf_sim_jump_zone_02_charging_station",
        "bf_sim_jump_zone_04_research_lab",
        "nav_documentation",
        "nav_founder",
        "topbar_overview_btn",
        "mob_nav_overview",
        "mob_nav_calculation",
        "mob_nav_simulation_3d",
    ):
        at.button(key=nav_key).click().run()
        assert len(at.exception) == 0, f"Exception on {nav_key}: {at.exception[0].value}"

    # Verify Phase 2 Yard collection & Charging Station staging end-to-end inside AppTest
    at.button(key="nav_simulation_3d").click().run()
    at.button(key="subnav_sim3d_blast-furnace-3d").click().run()
    at.button(key="bf3d_mode_simulator").click().run()
    at.button(key="bf_sim_jump_zone_01_raw_material_yard").click().run()
    at.button(key="bf_collect_btn_hematite").click().run()
    assert len(at.exception) == 0

    at.button(key="bf_sim_jump_zone_02_charging_station").click().run()
    at.button(key="bf_charge_load_ref").click().run()
    at.button(key="bf_stage_exp_btn").click().run()
    assert len(at.exception) == 0
    assert any("BF-" in str(el.value) for el in at.success)

    # Verify Phase 3 Zone 03 furnace ignition & Zone 05 active telemetry in AppTest
    at.button(key="bf_sim_jump_zone_03_blast_furnace").click().run()
    assert len(at.exception) == 0
    at.button(key="bf_zone03_ignite_btn").click().run()
    assert len(at.exception) == 0
    assert any("ignited" in str(el.value).lower() for el in at.success)

    at.button(key="bf_sim_jump_zone_05_control_archive").click().run()
    assert len(at.exception) == 0

    # Sign out returns cleanly to Auth Gate and Sign In works with registered credentials
    at.button(key="auth_logout_btn").click().run()
    assert len(at.exception) == 0
    assert at.session_state["auth_user"] is None

    at.text_input(key="auth_login_email").input("tester@thermoforge.dev")
    at.text_input(key="auth_login_password").input("Forge2026!")
    at.button(key="auth_login_submit").click().run()
    assert len(at.exception) == 0
    assert at.session_state["auth_user"]["nickname"] == "MetalTester"


def test_publication_packaging_and_metadata_files():
    required = [
        PROJECT_ROOT / "README.md",
        PROJECT_ROOT / "LICENSE",
        PROJECT_ROOT / "requirements.txt",
        PROJECT_ROOT / "pyproject.toml",
        PROJECT_ROOT / "Dockerfile",
        PROJECT_ROOT / ".dockerignore",
        PROJECT_ROOT / ".gitignore",
        PROJECT_ROOT / ".streamlit" / "config.toml",
        PROJECT_ROOT / ".streamlit" / "secrets.toml.example",
        PROJECT_ROOT / ".github" / "workflows" / "ci.yml",
    ]
    for path in required:
        assert path.is_file(), f"Missing publication file: {path}"
        assert "\u2014" not in path.read_text(encoding="utf-8"), f"Forbidden em dash in {path}"

    gitignore_txt = (PROJECT_ROOT / ".gitignore").read_text(encoding="utf-8")
    for pattern in ("assets/video/", "*:Zone.Identifier", "*_backup.py", "data/auth/"):
        assert pattern in gitignore_txt

    reqs = (PROJECT_ROOT / "requirements.txt").read_text(encoding="utf-8")
    for pkg in ("streamlit", "plotly", "pandas", "numpy", "requests"):
        assert pkg in reqs

    assert not (PROJECT_ROOT / "assets" / "founder" / "founder_portrait.jpeg:Zone.Identifier").exists()

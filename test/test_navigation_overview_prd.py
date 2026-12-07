"""Acceptance matrix tests for 5-destination navigation, Overview hero, typography, and legacy URLs."""

from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest

from app.ui.theme import NAV_ROUTE_KEYS, get_workstation_css

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_sidebar_five_destination_inventory_and_labels():
    labels = [label for label, _ in NAV_ROUTE_KEYS]
    assert labels == [
        "Overview",
        "Calculation",
        "3D Simulation",
        "Scientific Reference",
        "Founder",
    ]
    assert len(NAV_ROUTE_KEYS) == 5


def test_typography_pipeline_symbols_and_brand_rules():
    dark_css = get_workstation_css("dark")
    light_css = get_workstation_css("light")
    for css in (dark_css, light_css):
        assert "STIX Two Text" in css
        assert "Source Sans 3" in css
        assert "tabular-nums" in css
        assert "focus-visible" in css
        assert "KaTeX_Main" in css

    main_src = (PROJECT_ROOT / "app" / "main.py").read_text(encoding="utf-8")
    # Brand name removed from sidebar & topbar (logo only in sidebar; location marker in topbar)
    assert '<div class="tf-brand-title">ThermoForge</div>' not in main_src
    assert '<span class="tf-topbar-brand">ThermoForge</span>' not in main_src
    assert '<span class="tf-topbar-ver">V1.0</span>' not in main_src
    assert "thermoforge-overview-furnace.webp" in main_src
    assert "Run engineering calculations and explore blast furnace simulations." in main_src


def test_prd_navigation_overview_legacy_urls_and_studio_3d_cycles(tmp_path, monkeypatch):
    auth_db = tmp_path / "auth_prd.db"
    res_db = tmp_path / "res_prd.db"
    monkeypatch.setenv("THERMOFORGE_AUTH_DB_PATH", str(auth_db))
    monkeypatch.setenv("THERMOFORGE_RESEARCH_DB_PATH", str(res_db))

    at = AppTest.from_file(str(PROJECT_ROOT / "app" / "main.py"), default_timeout=25).run()
    at.text_input(key="auth_reg_email").input("prd@thermoforge.dev")
    at.text_input(key="auth_reg_nickname").input("PRDReviewer")
    at.text_input(key="auth_reg_password").input("Forge2026!")
    at.text_input(key="auth_reg_confirm").input("Forge2026!")
    at.button(key="auth_register_submit").click().run()
    assert len(at.exception) == 0

    # Overview tasks: Open Calculation -> Unit Converter default, switch to Sensible Heat, keep Calculation highlighted
    at.button(key="ov_open_calc_btn").click().run()
    assert at.session_state["main_navigation"] == "Calculation"
    assert at.session_state["calc_sub_module"] == "Unit Converter"
    assert at.query_params["page"] == "calculation"
    assert at.query_params["module"] == "unit-converter"

    at.button(key="subnav_calc_sensible-heat").click().run()
    assert at.session_state["main_navigation"] == "Calculation"
    assert at.session_state["calc_sub_module"] == "Sensible Heat"
    assert at.query_params["module"] == "sensible-heat"

    # Mobile Module selectbox stays synced & works cleanly
    at.selectbox(key="tf_mod_select_calc").select("Simulation Lab").run()
    assert at.session_state["calc_sub_module"] == "Simulation Lab"
    assert at.query_params["module"] == "simulation-lab"

    # Back to Overview -> Open 3D Simulation -> Studio default -> 3 cycles Studio <-> Blast Furnace 3D
    at.button(key="nav_overview").click().run()
    assert at.session_state["main_navigation"] == "Overview"
    at.button(key="ov_open_sim3d_btn").click().run()
    assert at.session_state["main_navigation"] == "3D Simulation"
    assert at.session_state["sim3d_sub_module"] == "Blast Furnace Studio"

    for _cycle in range(3):
        at.button(key="subnav_sim3d_blast-furnace-3d").click().run()
        assert len(at.exception) == 0
        assert at.session_state["sim3d_sub_module"] == "Blast Furnace 3D"
        assert at.query_params["module"] == "blast-furnace-3d"

        at.button(key="subnav_sim3d_blast-furnace-studio").click().run()
        assert len(at.exception) == 0
        assert at.session_state["sim3d_sub_module"] == "Blast Furnace Studio"
        assert at.query_params["module"] == "blast-furnace-studio"

    # Test legacy URL aliases directly through st.query_params (simulate bookmark / reload / Back-Forward)
    legacy_cases = [
        ("unit-converter", "Calculation", "Unit Converter"),
        ("ideal-gas-law", "Calculation", "Ideal Gas Law"),
        ("sensible-heat", "Calculation", "Sensible Heat"),
        ("simulation-lab", "Calculation", "Simulation Lab"),
        ("engineering-visualizer", "Calculation", "Engineering Visualizer"),
        ("blast-furnace-studio", "3D Simulation", "Blast Furnace Studio"),
        ("blast-furnace-3d", "3D Simulation", "Blast Furnace 3D"),
        ("documentation", "Scientific Reference", None),
    ]
    for legacy_slug, exp_parent, exp_child in legacy_cases:
        at.query_params["page"] = legacy_slug
        if "module" in at.query_params:
            del at.query_params["module"]
        at.run()
        assert len(at.exception) == 0
        assert at.session_state["main_navigation"] == exp_parent
        if exp_child is not None:
            if exp_parent == "Calculation":
                assert at.session_state["calc_sub_module"] == exp_child
            else:
                assert at.session_state["sim3d_sub_module"] == exp_child


def test_legacy_deep_link_preserved_across_auth_login(tmp_path, monkeypatch):
    """Deep-linked legacy URLs like ?page=sensible-heat persist right through login."""
    monkeypatch.setenv("THERMOFORGE_AUTH_DB_PATH", str(tmp_path / "auth_deep.db"))
    monkeypatch.setenv("THERMOFORGE_RESEARCH_DB_PATH", str(tmp_path / "res_deep.db"))

    at = AppTest.from_file(str(PROJECT_ROOT / "app" / "main.py"), default_timeout=20)
    at.query_params["page"] = "sensible-heat"
    at.run()
    assert len(at.exception) == 0

    at.text_input(key="auth_reg_email").input("deeplink@thermoforge.dev")
    at.text_input(key="auth_reg_nickname").input("DeepLinkQA")
    at.text_input(key="auth_reg_password").input("Forge2026!")
    at.text_input(key="auth_reg_confirm").input("Forge2026!")
    at.button(key="auth_register_submit").click().run()
    assert len(at.exception) == 0
    assert at.session_state["main_navigation"] == "Calculation"
    assert at.session_state["calc_sub_module"] == "Sensible Heat"
    assert at.query_params["page"] == "calculation"
    assert at.query_params["module"] == "sensible-heat"

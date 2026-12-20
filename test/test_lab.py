"""Lab integration with authentication, Calculation navigation and browser modules."""

from pathlib import Path
import shutil
import subprocess

import pytest
from streamlit.testing.v1 import AppTest

from app.studios.lab import _SCRIPT, storage_namespace

ROOT = Path(__file__).resolve().parents[1]


def test_lab_browser_namespace_is_stable_per_account():
    key = storage_namespace(" student@example.org ")
    assert key == storage_namespace("Student@EXAMPLE.ORG")
    assert key != storage_namespace("labmate@example.org")
    assert "student" not in key


def test_lab_deep_link_and_navigation(tmp_path, monkeypatch):
    monkeypatch.setenv("THERMOFORGE_AUTH_DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("THERMOFORGE_RESEARCH_DB_PATH", str(tmp_path / "research.db"))
    monkeypatch.setenv("THERMOFORGE_SESSION_SECRET", "local-test-secret-thermoforge-lab")
    at = AppTest.from_file(str(ROOT / "app" / "main.py"), default_timeout=25)
    at.query_params["page"] = "calculation"
    at.query_params["module"] = "thermoforge-lab"
    at.run()
    assert not at.exception
    assert not at.get("bidi_component")
    at.text_input(key="auth_reg_email").input("lab@example.org")
    at.text_input(key="auth_reg_nickname").input("LabUser")
    at.text_input(key="auth_reg_password").input("Forge2026!")
    at.text_input(key="auth_reg_confirm").input("Forge2026!")
    at.button(key="auth_register_submit").click().run()
    assert not at.exception
    assert at.session_state["main_navigation"] == "Calculation"
    assert at.session_state["calc_sub_module"] == "ThermoForge Lab"
    assert at.get("bidi_component")
    at.selectbox(key="tf_mod_select_calc").select("Simulation Lab").run()
    assert not at.exception
    assert at.query_params["module"] == "simulation-lab"
    assert not at.get("bidi_component")
    at.button(key="subnav_calc_thermoforge-lab").click().run()
    assert not at.exception
    assert at.query_params["module"] == "thermoforge-lab"
    at.button(key="nav_overview").click().run()
    at.button(key="ov_open_lab_btn").click().run()
    assert not at.exception
    assert at.query_params["module"] == "thermoforge-lab"


def test_lab_course_entry_and_resume(tmp_path, monkeypatch):
    monkeypatch.setenv("THERMOFORGE_AUTH_DB_PATH", str(tmp_path / "local.db"))
    monkeypatch.setenv("THERMOFORGE_RESEARCH_DB_PATH", str(tmp_path / "research.db"))
    at = AppTest.from_file(str(ROOT / "app" / "main.py"), default_timeout=25).run()
    for key, value in (
        ("email", "entry@example.org"), ("nickname", "CourseUser"),
        ("password", "Forge2026!"), ("confirm", "Forge2026!"),
    ):
        at.text_input(key="auth_reg_" + key).input(value)
    at.button(key="auth_register_submit").click().run()
    for action in ("ov_course_btn", "ov_resume_btn"):
        at.text_input(key="ov_lab_search").input("MG2213")
        at.button(key=action).click().run()
        assert not at.exception
        assert at.query_params["module"] == "thermoforge-lab"
        assert at.get("bidi_component")
        at.button(key="nav_overview").click().run()


def test_lab_browser_calculations():
    node = shutil.which("node")
    if not node or int(subprocess.check_output(
        [node, "-p", "process.versions.node.split('.')[0]"], text=True
    )) < 20:
        pytest.skip("Node 20+ required for the browser calculation tests")
    # The Streamlit runtime loads a single ES module with the imports removed.
    subprocess.run(
        [node, "--input-type=module", "--check"], input=_SCRIPT, text=True, check=True
    )
    subprocess.run(
        [node, "--test", *sorted(str(f) for f in (ROOT / "test").glob("lab*.test.mjs"))],
        cwd=ROOT,
        check=True,
    )

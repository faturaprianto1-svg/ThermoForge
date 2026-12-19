"""Contract tests for hosted Supabase Auth, independent of live credentials."""

import shutil
import subprocess
from pathlib import Path
from unittest.mock import Mock

import pytest
import requests

from thermoforge.auth import AuthError, AuthValidationError, InvalidCredentialsError
from thermoforge.auth.cloud import SITE, CloudAuth, VerificationRequired, cloud_config

IDENTITY = {
    "id": "f4072cd3-4d5e-4699-9e92-de5224b160fe",
    "email": "test@example.org",
    "email_confirmed_at": "2026-01-01",
    "user_metadata": {"nickname": "Test User", "email": "spoof@example.org"},
}


def reply(data, status=200):
    return Mock(status_code=status, json=lambda: data)


@pytest.fixture
def cloud(monkeypatch):
    service = CloudAuth(
        {"url": "https://cloud.example.org", "key": "sb_publishable_test"}
    )
    request = Mock()
    monkeypatch.setattr(requests, "request", request)
    return service, request


def test_only_official_deployment_uses_built_in_cloud(monkeypatch):
    monkeypatch.delenv("THERMOFORGE_SUPABASE_PUBLISHABLE_KEY", raising=False)
    assert cloud_config(SITE + "/~/+/")["key"].startswith("sb_publishable_")
    assert cloud_config("https://thermoforge-v1.streamlit.app.example.org") is None
    assert cloud_config("http://localhost:8501") is None
    monkeypatch.setenv("THERMOFORGE_SUPABASE_URL", "https://test.example.org")
    monkeypatch.setenv("THERMOFORGE_SUPABASE_PUBLISHABLE_KEY", "sb_secret_example")
    with pytest.raises(ValueError):
        cloud_config(None)


@pytest.mark.parametrize("result", [IDENTITY, {"user": IDENTITY}])
def test_signup_requires_confirmation(cloud, result):
    service, request = cloud
    request.return_value = reply(result)
    with pytest.raises(VerificationRequired):
        service.register_user(
            email=IDENTITY["email"], nickname="Lab Test", password="Example!4"
        )
    assert service.session is None
    assert service.pending_signup == IDENTITY["id"]
    assert request.call_args.kwargs["params"] == {"redirect_to": SITE + "/"}
    assert request.call_args.kwargs["json"]["data"] == {"nickname": "Lab Test"}
    with pytest.raises(AuthValidationError):
        service.register_user(
            email=IDENTITY["email"], nickname="Lab Test", password="short"
        )
    assert request.call_count == 1


@pytest.mark.parametrize("valid", [True, False])
def test_signup_callback_checks_auth_before_opening_overview(cloud, monkeypatch, valid):
    from app.ui import cloud_session

    service, request = cloud
    if valid:
        request.side_effect = [reply(IDENTITY), reply([{"nickname": "Test User"}])]
    else:
        request.return_value = reply({"error_code": "bad_jwt"}, 401)
    state = {}
    monkeypatch.setattr(cloud_session, "st", Mock(session_state=state))
    event = Mock(confirmation={"outcome": "signup", "access": "browser-token"})
    monkeypatch.setattr(cloud_session, "_bridge", Mock(return_value=event))
    authenticated = Mock()
    cloud_session.sync_session(service, authenticated)
    lookup = request.call_args_list[0]
    assert lookup.args[1].endswith("/auth/v1/user")
    assert lookup.kwargs["headers"]["Authorization"] == "Bearer browser-token"
    if valid:
        assert authenticated.call_args.args[0].user_id == IDENTITY["id"]
        assert authenticated.call_args.kwargs == {"verified_signup": True}
        assert state["_tf_access"] == "browser-token"
    else:
        authenticated.assert_not_called()
        assert "_tf_access" not in state
        assert state["_tf_clear"]


def test_verified_identity_session_and_local_logout(cloud):
    service, request = cloud
    request.side_effect = [
        reply(
            {
                "user": IDENTITY,
                "access_token": "access",
                "refresh_token": "refresh",
                "expires_at": 2000000000,
            }
        ),
        reply([]),
        reply({}),
        reply(IDENTITY),
        reply([{"nickname": "Test User"}]),
        reply({}),
    ]
    user = service.authenticate_user(email=IDENTITY["email"], password="Example!4")
    assert user.email == IDENTITY["email"]
    assert service.session["user_id"] == user.user_id
    assert request.call_args.kwargs["json"] == {"nickname": "Test User"}
    assert service.restore("access") == user
    lookup = request.call_args_list[3]
    assert lookup.args[1].endswith("/auth/v1/user")
    assert lookup.kwargs["headers"]["Authorization"] == "Bearer access"
    service.logout("access")
    assert request.call_args.kwargs["params"] == {"scope": "local"}


def test_reject_invalid_expired_or_unconfirmed_session(cloud):
    service, request = cloud
    request.side_effect = [
        reply({"error_code": "bad_jwt"}, 401),
        reply({**IDENTITY, "email_confirmed_at": None}),
        requests.Timeout(),
    ]
    with pytest.raises(InvalidCredentialsError):
        service.restore("")
    with pytest.raises(InvalidCredentialsError):
        service.restore("invalid")
    with pytest.raises(VerificationRequired):
        service.restore("unconfirmed")
    with pytest.raises(AuthError):
        service.restore("offline")
    assert request.call_count == 3
    assert service.session is None


def test_browser_session_and_sync():
    node = shutil.which("node")
    if (
        not node
        or int(
            subprocess.check_output(
                [node, "-p", "process.versions.node.split('.')[0]"], text=True
            )
        )
        < 20
    ):
        pytest.skip("Requires Node 20 or later")
    subprocess.run(
        [node, "--test", str(Path(__file__).with_name("cloud.test.mjs"))], check=True
    )

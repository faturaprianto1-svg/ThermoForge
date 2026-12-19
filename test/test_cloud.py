"""Contract tests for hosted Supabase Auth, independent of live credentials."""

import hashlib
import shutil
import subprocess
import time
from dataclasses import replace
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
    assert service.pending_signup.user_id == IDENTITY["id"]
    assert service.pending_signup.email == IDENTITY["email"]
    assert request.call_args.kwargs["params"] == {"redirect_to": SITE + "/"}
    proof = service.pending_signup.proof
    assert request.call_args.kwargs["json"]["data"] == {
        "nickname": "Lab Test",
        "tf_signup_digest": hashlib.sha256(proof.encode()).hexdigest(),
    }
    assert proof not in str(request.call_args)
    assert "Example!4" not in vars(service.pending_signup).values()
    with pytest.raises(AuthValidationError):
        service.register_user(
            email=IDENTITY["email"], nickname="Lab Test", password="short"
        )
    assert request.call_count == 1


@pytest.fixture
def waiting(cloud):
    service, request = cloud
    request.return_value = reply({"id": IDENTITY["id"]})
    with pytest.raises(VerificationRequired):
        service.register_user(
            email=IDENTITY["email"], nickname="Lab Test", password="Example!4"
        )
    request.reset_mock()
    return service, request, service.pending_signup


def test_phone_confirmation_wakes_one_open_registration(waiting, monkeypatch):
    from app.ui import cloud_session

    service, request, wait = waiting
    request.side_effect = [
        reply(True),
        reply(
            {
                "user": IDENTITY,
                "access_token": "own-session",
                "refresh_token": "own-refresh",
                "expires_at": 2000000000,
            }
        ),
        reply([{"nickname": "Lab Test"}]),
    ]
    state = {
        "_tf_signup_wait": wait,
        "auth_reg_email": wait.email,
        "auth_reg_password": "Example!4",
    }
    monkeypatch.setattr(cloud_session, "st", Mock(session_state=state))
    event = Mock(result={"id": wait.user_id, "outcome": "ready"})
    watcher = Mock(return_value=event)
    monkeypatch.setattr(cloud_session, "_watch", watcher)
    accept = Mock()
    cloud_session.render_signup_wait(service, accept)
    cloud_session.render_signup_wait(service, accept)
    assert "_tf_signup_wait" not in state
    assert "Example!4" not in str(watcher.call_args)
    assert request.call_count == 3
    check, login, _ = request.call_args_list
    assert check.args[1].endswith("/rpc/thermoforge_signup_confirmed")
    assert check.kwargs["json"] == {"signup_id": wait.user_id, "proof": wait.proof}
    assert login.kwargs["params"] == {"grant_type": "password"}
    assert service.session["access_token"] == "own-session"
    accept.assert_called_once()
    assert accept.call_args.kwargs == {"verified_signup": True}


@pytest.mark.parametrize(
    "case", ["expired", "edited", "unconfirmed", "wrong id", "revoked"]
)
def test_status_notification_cannot_grant_access(waiting, case):
    service, request, wait = waiting
    if case == "expired":
        wait = replace(wait, deadline=time.monotonic() - 1)
    email = "changed@example.org" if case == "edited" else wait.email
    request.side_effect = [
        reply(case != "unconfirmed"),
        reply({"user": {**IDENTITY, "id": "unrelated"}})
        if case == "wrong id"
        else reply({"error_code": "invalid_credentials"}, 400),
    ]
    with pytest.raises(AuthError):
        service.finish_signup(wait, email=email, password="Example!4")
    assert service.session is None
    assert request.call_count == {"expired": 0, "edited": 0, "unconfirmed": 1}.get(
        case, 2
    )


def test_cancelled_registration_ignores_late_notification(waiting, monkeypatch):
    from app.ui import cloud_session

    service, request, wait = waiting
    monkeypatch.setattr(
        cloud_session, "st", Mock(session_state={"_tf_signup_wait": wait})
    )
    cloud_session.cancel_signup_wait()
    accept = Mock()
    cloud_session.render_signup_wait(service, accept)
    request.assert_not_called()
    accept.assert_not_called()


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

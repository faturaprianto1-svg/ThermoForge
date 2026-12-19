"""Session transport for Streamlit Cloud, where app cookies can be filtered."""

import time
from pathlib import Path

import streamlit as st

from thermoforge.auth import AuthError, AuthValidationError, InvalidCredentialsError
from thermoforge.auth.cloud import CloudAuth

_bridge = st.components.v2.component(
    "thermoforge_session_v5",
    html='<div id="tf-session" role="status"></div>',
    js=Path(__file__).with_name("session.mjs").read_text(encoding="utf-8"),
)


_watch = st.components.v2.component(
    "thermoforge_signup_wait",
    html='<div id="tf-signup-wait" role="status"></div>',
    js=Path(__file__).with_name("signup_wait.mjs").read_text(encoding="utf-8"),
)


def cancel_signup_wait():
    st.session_state.pop("_tf_signup_wait", None)


def render_signup_wait(service: CloudAuth, on_authenticated):
    """Only the live registration form can request its own independent sign-in."""
    wait = st.session_state.get("_tf_signup_wait")
    if not wait:
        return
    st.info(
        "Check your inbox. Open the link on your phone or here. Keep this tab open "
        "and it will go straight to Overview after verification. Automatic sign-in "
        "stops after 10 minutes or if you edit or reload this form. "
        "Already have an account? Use Sign In."
    )
    event = _watch(
        key="tf_signup_watch",
        data={
            **service.config,
            "id": wait.user_id,
            "proof": wait.proof,
            "remaining": max(0, int((wait.deadline - time.monotonic()) * 1000)),
        },
        on_result_change=lambda: None,
    )
    st.button("Stop automatic sign-in", key="tf_stop_wait", on_click=cancel_signup_wait)
    result = getattr(event, "result", None)
    if not isinstance(result, dict) or result.get("id") != wait.user_id:
        return
    # Consume before any network call. A rerun or a failed login cannot retry it.
    cancel_signup_wait()
    outcome = result.get("outcome")
    if time.monotonic() >= wait.deadline:
        outcome = "expired"
    notices = {
        "expired": "Automatic sign-in timed out. Sign in after verifying your email.",
        "conflict": "Another account is signed in. Reload this tab to continue with it.",
        "cancelled": "Automatic sign-in stopped because another tab changed accounts.",
    }
    message = notices.get(
        outcome, "Automatic sign-in unavailable. Sign in after verifying your email."
    )
    try:
        user = None
        if outcome == "shared":
            user = service.restore(result.get("access"))
        elif outcome == "ready":
            # Read the existing widget only once. Never copy a password to the
            # waiting record, an API status request or browser storage.
            user = service.finish_signup(
                wait,
                email=st.session_state.get("auth_reg_email"),
                password=st.session_state.get("auth_reg_password"),
            )
        if user and user.user_id == wait.user_id and user.email == wait.email:
            on_authenticated(user, verified_signup=True)
            if outcome == "shared":
                st.session_state["_tf_access"] = result["access"]
        else:
            st.session_state["_tf_confirmation_message"] = message
    except (AuthError, AuthValidationError):
        st.session_state["_tf_confirmation_message"] = message
    st.rerun()


def begin_session(service: CloudAuth):
    cancel_signup_wait()
    session = service.session
    st.session_state["_tf_login"] = session
    st.session_state["_tf_access"] = session["access_token"]
    st.session_state["_tf_checked"] = True


def end_session(service: CloudAuth):
    cancel_signup_wait()
    token = st.session_state.pop("_tf_access", None)
    if token:
        try:
            service.logout(token)
        except AuthError:
            st.session_state["_tf_logout_warning"] = True
    st.session_state.pop("_tf_login", None)
    st.session_state["_tf_checked"] = True
    st.session_state["_tf_clear"] = True


def sync_session(service: CloudAuth, on_authenticated):
    state = st.session_state
    session = state.pop("_tf_login", None)
    current = state.get("_tf_access")
    mode = "idle" if state.get("_tf_checked") else "restore"
    if current:
        mode = "active"
    if session:
        mode = "login"
    if state.pop("_tf_clear", False):
        mode = "clear"
    event = _bridge(
        key="tf_cloud_auth",
        data={**service.config, "mode": mode, "session": session, "current": current},
        on_access_change=lambda: None,
        on_confirmation_change=lambda: None,
    )
    if state.pop("_tf_logout_warning", False):
        st.warning("Signed out here. Supabase could not confirm remote sign-out.")
    message = state.pop("_tf_confirmation_message", None)
    if message:
        st.info(message)
    if mode not in ("restore", "active"):
        return
    confirmation = getattr(event, "confirmation", None)
    token = getattr(event, "access", None)
    verified = False
    if mode == "restore" and isinstance(confirmation, dict):
        token = confirmation.get("access", "")
        outcome = confirmation.get("outcome")
        verified = outcome == "signup"
        notices = {
            "expired": "This link has expired or was already used. Sign in if you already confirmed your email.",
            "conflict": "Another account is signed in. Sign out before signing in with your confirmed email.",
            "failed": "Could not complete automatic sign-in. Try signing in with your confirmed email.",
        }
        if outcome in notices:
            state["_tf_confirmation_message"] = notices[outcome]
    if token is not None:
        if current and current == token:
            return
        try:
            user = service.restore(token) if token else None
        except InvalidCredentialsError:
            user = None
            state["_tf_clear"] = True
        except AuthError as exc:
            st.error(str(exc))
            st.info("Reload to retry. Your saved session is unchanged.")
            st.stop()
        if user:
            prior = state.get("auth_user")
            if verified:
                on_authenticated(user, verified_signup=True)
            elif not prior or prior.get("user_id") != user.user_id:
                on_authenticated(user)
            state["_tf_access"] = token
        else:
            state.pop("_tf_access", None)
            state["auth_user"] = None
        state["_tf_checked"] = True
        st.rerun()
    if mode == "restore":
        st.caption("Restoring your session…")
        st.stop()

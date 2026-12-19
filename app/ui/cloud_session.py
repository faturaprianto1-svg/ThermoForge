"""Session transport for Streamlit Cloud, where app cookies can be filtered."""

from pathlib import Path

import streamlit as st

from thermoforge.auth import AuthError, InvalidCredentialsError
from thermoforge.auth.cloud import CloudAuth

_bridge = st.components.v2.component(
    "thermoforge_session_v3",
    html='<div id="tf-session" role="status"></div>',
    js=Path(__file__).with_name("session.mjs").read_text(encoding="utf-8"),
)


_remember = st.components.v2.component(
    "thermoforge_signup_intent",
    html="<span hidden></span>",
    js="""export default function remember({data}) {
        try {
            localStorage.setItem("thermoforge:signup:" + data.url,
                JSON.stringify({id:data.id, until:Date.now()+3600000}));
        } catch { /* The link can still be confirmed explicitly. */ }
    }""",
)


def remember_signup(service: CloudAuth):
    """Bind automatic sign-in to this browser's registration, without credentials."""
    _remember(data={"url": service.config["url"], "id": service.pending_signup})


def begin_session(service: CloudAuth):
    session = service.session
    st.session_state["_tf_login"] = session
    st.session_state["_tf_access"] = session["access_token"]
    st.session_state["_tf_checked"] = True


def end_session(service: CloudAuth):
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
    if mode in ("login", "clear"):
        return
    confirmation = getattr(event, "confirmation", None)
    token = getattr(event, "access", None)
    verified = False
    if isinstance(confirmation, dict):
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
    elif mode == "idle":
        return
    if token is not None:
        if current and current == token and not confirmation:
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

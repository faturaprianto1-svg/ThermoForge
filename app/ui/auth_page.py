"""Authentication gate UI (Sign In and Create Account) for ThermoForge V1."""

from __future__ import annotations

from collections.abc import Callable
from html import escape

import streamlit as st

from thermoforge.auth import (
    AuthError,
    AuthValidationError,
    HybridAuthService,
    check_password_rules,
)
from thermoforge.auth.cloud import CloudAuth, VerificationRequired


def _render_html(html_str: str) -> None:
    cleaned = "\n".join(line.strip() for line in html_str.strip().splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def _render_password_checklist(password: str, confirm_password: str) -> None:
    rules = check_password_rules(password)
    has_typed = bool(password)
    match_ok = bool(password) and password == confirm_password

    items = [
        ("8+ characters", rules["min_length"]),
        ("Letters (A-Z)", rules["has_letter"]),
        ("Numbers (0-9)", rules["has_digit"]),
        ("Symbols (!@#$%)", rules["has_symbol"]),
        ("No spaces", rules["no_whitespace"] if has_typed else False),
        ("Passwords match", match_ok),
    ]

    badges: list[str] = []
    for label, passed in items:
        if not has_typed and label != "Passwords match":
            cls = "tf-pw-pill idle"
            icon = "○"
        elif label == "Passwords match" and not confirm_password:
            cls = "tf-pw-pill idle"
            icon = "○"
        elif passed:
            cls = "tf-pw-pill ok"
            icon = "✓"
        else:
            cls = "tf-pw-pill miss"
            icon = "!"
        badges.append(f'<span class="{cls}"><span>{icon}</span><span>{escape(label)}</span></span>')

    _render_html(
        f"""
        <div class="tf-pw-rules">
            <div class="tf-pw-rules-title">Password Requirements</div>
            <div class="tf-pw-pills">{"".join(badges)}</div>
        </div>
        """
    )


def render_auth_gate(
    *,
    auth_service: HybridAuthService | CloudAuth,
    hero_uri: str | None,
    logo_uri: str | None = None,
    on_authenticated: Callable[..., None],
) -> None:
    """Render the responsive Sign In / Registration gate for ThermoForge."""
    st.markdown('<div class="tf-auth-gate-root" style="display:none;"></div>', unsafe_allow_html=True)

    if hero_uri:
        st.markdown(
            f"""
            <style>
            .stApp .st-key-tf_auth_hero_panel {{
                background-image:
                    linear-gradient(180deg, rgba(22, 20, 19, 0.84) 0%, rgba(22, 20, 19, 0.72) 48%, rgba(22, 20, 19, 0.94) 100%),
                    url("{hero_uri}") !important;
                background-size: cover !important;
                background-position: center !important;
            }}
            </style>
            """,
            unsafe_allow_html=True,
        )

    cloud = isinstance(auth_service, CloudAuth)
    if cloud:
        from app.ui.cloud_session import cancel_signup_wait, render_signup_wait

    left_col, right_col = st.columns([1.02, 1.12], gap="large")

    with left_col:
        with st.container(key="tf_auth_hero_panel"):
            brand_lockup = (
                f"""
                <div class="tf-auth-brand-row">
                    <img class="tf-auth-brand-img" src="{logo_uri}" alt="ThermoForge emblem" />
                    <div class="tf-eyebrow">Member Access</div>
                </div>
                """
                if logo_uri
                else '<div class="tf-eyebrow">Member Access</div>'
            )
            _render_html(
                f"""
                <div class="tf-auth-hero">
                    {brand_lockup}
                    <h1 class="tf-auth-hero-title">Engineering Beyond Calculation.</h1>
                    <p class="tf-auth-hero-copy">
                        Create your personal account with an email address and custom nickname to access
                        step-by-step thermodynamic solvers, P-V cycle plots, NIST-JANAF equilibrium workbenches,
                        and interactive 3D Blast Furnace Studio models.
                    </p>
                    <div class="tf-auth-highlights">
                        <div class="tf-auth-hl-item">
                            <strong>Deterministic Calculators</strong>
                            <span>Unit Converter, Ideal Gas Law, and Sensible Heat with stacked derivations.</span>
                        </div>
                        <div class="tf-auth-hl-item">
                            <strong>Blast Furnace Studio &amp; 3D</strong>
                            <span>Closed First-Law mass &amp; heat balances, 3-mode Sankey, and Three.js cutaways.</span>
                        </div>
                    </div>
                </div>
                """
            )

    with right_col:
        with st.container(key="tf_auth_card"):
            _render_html(
                """
                <div class="tf-auth-card-head">
                    <div class="tf-eyebrow">Account Portal</div>
                    <h2>Welcome to ThermoForge</h2>
                    <p>Sign in with your account or register a new profile to continue.</p>
                </div>
                """
            )

            tab_signin, tab_register = st.tabs(["Sign In", "Create Account"])

            with tab_signin:
                login_email = st.text_input(
                    "Email Address",
                    placeholder="you@example.com",
                    key="auth_login_email",
                    on_change=cancel_signup_wait if cloud else None,
                )
                login_password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password",
                    key="auth_login_password",
                    on_change=cancel_signup_wait if cloud else None,
                )
                if st.button(
                    "Sign In to ThermoForge",
                    type="primary",
                    width="stretch",
                    key="auth_login_submit",
                    on_click=cancel_signup_wait if cloud else None,
                ):
                    try:
                        user = auth_service.authenticate_user(
                            email=login_email,
                            password=login_password,
                        )
                        on_authenticated(user)
                        st.rerun()
                    except VerificationRequired as exc:
                        st.info(str(exc))
                    except (AuthValidationError, AuthError) as exc:
                        st.error(str(exc))

                st.caption("New to ThermoForge? Select the **Create Account** tab above to register.")

            with tab_register:
                if isinstance(auth_service, CloudAuth):
                    st.caption(
                        "Moving from a local account? Use the same email, confirm it, then "
                        "open Lab in your original browser to sync saved projects. "
                        "If your nickname is taken, a unique name will be assigned."
                    )
                reg_email = st.text_input(
                    "Email Address",
                    placeholder="engineer@domain.com",
                    key="auth_reg_email",
                    on_change=cancel_signup_wait if cloud else None,
                )
                reg_nickname = st.text_input(
                    "Custom Nickname",
                    placeholder="Unique display nickname (2 to 32 characters)",
                    help="Nicknames must be unique across all ThermoForge members (case-insensitive).",
                    key="auth_reg_nickname",
                    on_change=cancel_signup_wait if cloud else None,
                )
                reg_password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Min. 8 chars: letters, numbers & symbols",
                    key="auth_reg_password",
                    on_change=cancel_signup_wait if cloud else None,
                )
                reg_confirm = st.text_input(
                    "Confirm Password",
                    type="password",
                    placeholder="Re-enter your password",
                    key="auth_reg_confirm",
                    on_change=cancel_signup_wait if cloud else None,
                )

                _render_password_checklist(reg_password, reg_confirm)

                if st.button(
                    "Create Account" if isinstance(auth_service, CloudAuth) else "Create Account & Enter",
                    type="primary",
                    width="stretch",
                    key="auth_register_submit",
                    disabled=cloud and bool(st.session_state.get("_tf_signup_wait")),
                ):
                    try:
                        user = auth_service.register_user(
                            email=reg_email,
                            nickname=reg_nickname,
                            password=reg_password,
                            confirm_password=reg_confirm,
                        )
                        on_authenticated(user)
                        st.rerun()
                    except VerificationRequired as exc:
                        if cloud and auth_service.pending_signup:
                            st.session_state["_tf_signup_wait"] = auth_service.pending_signup
                            st.rerun()
                        st.info(str(exc))
                    except (AuthValidationError, AuthError) as exc:
                        st.error(str(exc))

                if cloud:
                    render_signup_wait(auth_service, on_authenticated)

            if isinstance(auth_service, CloudAuth):
                backend_note = "Supabase Auth · Secure cloud storage for Lab projects."
            elif auth_service.backend_name == "supabase":
                backend_note = "Storage: Cloud database active (Supabase)."
            else:
                backend_note = (
                    "Storage: Local database active (configure Supabase in Secrets for permanent cloud persistence)."
                )
            _render_html(f'<div class="tf-auth-footer-note">{escape(backend_note)}</div>')

"""Supabase Auth and owner-scoped profiles. Only the public client key is used."""

from __future__ import annotations

import hashlib
import os
import secrets
import time
from dataclasses import dataclass, field
from urllib.parse import urlsplit
from uuid import UUID

import requests

from .store import (
    _RESERVED_NICKNAME_OWNERS,
    AuthError,
    AuthStorageError,
    AuthUser,
    DuplicateNicknameError,
    InvalidCredentialsError,
)
from .validation import (
    AuthValidationError,
    normalize_nickname_key,
    validate_email,
    validate_nickname,
    validate_password,
)

SITE = "https://thermoforge-v1.streamlit.app"
# This key is intended for public clients. Postgres checks the user's JWT via RLS.
_PRODUCTION = {
    "url": "https://rexdnictzdfmcyptblvh.supabase.co",
    "key": "sb_publishable_i5TMJnJjtykHeO4l7yF8gw_AJthotKl",
}
_UNAVAILABLE = "Unable to reach Supabase. Check your connection and try again."


def cloud_config(url: str | None) -> dict[str, str] | None:
    """Keep other installations offline unless their owner explicitly opts in."""
    key = os.getenv("THERMOFORGE_SUPABASE_PUBLISHABLE_KEY", "")
    if key:
        endpoint = os.environ["THERMOFORGE_SUPABASE_URL"].rstrip("/")
        if not key.startswith("sb_publishable_") or not endpoint.startswith("https://"):
            raise ValueError("Use an HTTPS Supabase URL and a publishable key.")
        return {"url": endpoint, "key": key}
    if urlsplit(url or "").hostname == urlsplit(SITE).hostname:
        return _PRODUCTION.copy()
    return None


class VerificationRequired(AuthError):
    """A signup is pending confirmation. It does not authorize a session."""


@dataclass(frozen=True)
class SignupWait:
    """Short-lived signal for one registration. Contains no login credentials."""

    user_id: str
    email: str
    proof: str = field(repr=False)
    deadline: float


class CloudAuth:
    backend_name = "supabase-auth"

    def __init__(self, config: dict[str, str]):
        self.config = config
        self.session: dict | None = None
        self.pending_signup: SignupWait | None = None

    def _request(self, path, *, token="", body=None, params=None):
        headers = {"apikey": self.config["key"]}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        try:
            response = requests.request(
                "POST" if body is not None else "GET",
                self.config["url"] + path,
                headers=headers,
                json=body,
                params=params,
                timeout=(5, 12),
                allow_redirects=False,
            )
            if response.status_code in (201, 204) and not response.content:
                return None
            result = response.json()
        except (requests.RequestException, ValueError):
            raise AuthStorageError(_UNAVAILABLE) from None
        if 200 <= response.status_code < 300:
            return result
        code = result.get("error_code") if isinstance(result, dict) else None
        if response.status_code == 429:
            raise AuthError(
                "Too many requests. Wait a few minutes before trying again."
            )
        if code == "email_not_confirmed":
            raise VerificationRequired(
                "Open the verification link in your email to continue."
            )
        if code == "email_address_not_authorized":
            raise AuthError(
                "Email delivery is restricted. The site owner needs to configure SMTP in Supabase."
            )
        if code == "invalid_credentials":
            raise InvalidCredentialsError(
                "Incorrect email or password. If you used the previous local version, "
                "create your cloud account once with the same email."
            )
        if response.status_code in (401, 403) or code in (
            "bad_jwt",
            "session_not_found",
        ):
            raise InvalidCredentialsError(
                "Your session has expired. Please sign in again."
            )
        if response.status_code == 409:
            raise DuplicateNicknameError("Nickname unavailable.")
        if response.status_code >= 500:
            raise AuthStorageError(_UNAVAILABLE)
        raise AuthError(
            "Unable to process this request. Check your details and try again."
        )

    @staticmethod
    def _nickname(email, value):
        clean = validate_nickname(value)
        owners = _RESERVED_NICKNAME_OWNERS.get(normalize_nickname_key(clean))
        if owners is not None and email not in owners:
            raise DuplicateNicknameError("This nickname is reserved.")
        return clean

    def _profile(self, user: dict, token: str) -> AuthUser:
        # Only accept an identity returned by Auth, never client-supplied metadata.
        uid = str(UUID(user["id"]))
        email = validate_email(user["email"])
        if not user.get("email_confirmed_at"):
            raise VerificationRequired("Confirm your email before signing in.")
        path = "/rest/v1/thermoforge_profiles"
        rows = self._request(
            path, token=token, params={"select": "nickname", "user_id": f"eq.{uid}"}
        )
        fallback = f"Member-{uid[:12]}"
        if rows:
            nickname = rows[0]["nickname"]
        else:
            # Claim a unique display name only after email confirmation. A duplicate
            # must not lock an already confirmed user out of their account.
            try:
                nickname = self._nickname(
                    email, (user.get("user_metadata") or {}).get("nickname")
                )
            except (DuplicateNicknameError, AuthValidationError):
                nickname = fallback
            try:
                self._request(path, token=token, body={"nickname": nickname})
            except DuplicateNicknameError:
                rows = self._request(path, token=token, params={"select": "nickname"})
                if rows:
                    nickname = rows[0]["nickname"]
                else:
                    nickname = fallback
                    self._request(path, token=token, body={"nickname": nickname})
        try:
            nickname = self._nickname(email, nickname)
        except (DuplicateNicknameError, AuthValidationError):
            nickname = fallback
        return AuthUser(
            email=email,
            nickname=nickname,
            user_id=uid,
            created_at=user.get("created_at", ""),
            backend=self.backend_name,
        )

    def _accept_login(self, result: dict) -> AuthUser:
        token = result["access_token"]
        user = self._profile(result["user"], token)
        self.session = {
            "access_token": token,
            "refresh_token": result["refresh_token"],
            "expires_at": result["expires_at"],
            "user_id": user.user_id,
        }
        return user

    def register_user(self, *, email, nickname, password, confirm_password=None):
        email = validate_email(email)
        nickname = self._nickname(email, nickname)
        validate_password(password)
        if confirm_password is not None and confirm_password != password:
            raise AuthValidationError("Password confirmation does not match.")
        self.pending_signup = None
        proof = secrets.token_hex(32)
        deadline = time.monotonic() + 600
        metadata = {
            "nickname": nickname,
            "tf_signup_digest": hashlib.sha256(proof.encode()).hexdigest(),
        }
        result = self._request(
            "/auth/v1/signup",
            params={"redirect_to": SITE + "/"},
            body={"email": email, "password": password, "data": metadata},
        )
        if not result.get("access_token"):
            user_id = result.get("id") or (result.get("user") or {}).get("id")
            if user_id:
                self.pending_signup = SignupWait(user_id, email, proof, deadline)
            raise VerificationRequired(
                "Check your inbox. Open the verification link on any device. "
                "If you already have an account, use Sign In."
            )
        return self._accept_login(result)

    def finish_signup(self, wait: SignupWait, *, email, password):
        """Recheck the notification and request exactly one independent session."""
        if (
            time.monotonic() >= wait.deadline
            or validate_email(email) != wait.email
            or not password
        ):
            raise InvalidCredentialsError(
                "Registration changed or expired. Please sign in."
            )
        confirmed = self._request(
            "/rest/v1/rpc/thermoforge_signup_confirmed",
            body={"signup_id": wait.user_id, "proof": wait.proof},
        )
        if confirmed is not True or time.monotonic() >= wait.deadline:
            raise VerificationRequired(
                "Automatic sign-in ended. Sign in after confirming your email."
            )
        return self.authenticate_user(
            email=wait.email, password=password, expected_id=wait.user_id
        )

    def authenticate_user(self, *, email, password, expected_id=None):
        if not password:
            raise AuthValidationError("Please enter your password.")
        result = self._request(
            "/auth/v1/token",
            params={"grant_type": "password"},
            body={"email": validate_email(email), "password": password},
        )
        if (
            expected_id is not None
            and (result.get("user") or {}).get("id") != expected_id
        ):
            raise InvalidCredentialsError("The account changed. Please sign in.")
        return self._accept_login(result)

    def restore(self, token: str) -> AuthUser:
        if not isinstance(token, str) or not token or len(token) > 16384:
            raise InvalidCredentialsError("Please sign in again.")
        return self._profile(self._request("/auth/v1/user", token=token), token)

    def logout(self, token: str) -> None:
        self._request(
            "/auth/v1/logout", params={"scope": "local"}, body={}, token=token
        )

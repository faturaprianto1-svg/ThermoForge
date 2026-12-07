"""Signed stateless session token utilities for hard-refresh authentication persistence."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import time
from typing import Any, Mapping

_DEFAULT_SECRET_PATH = Path(__file__).resolve().parents[2] / "data" / "auth" / ".session_secret"
_DEFAULT_TTL_SECONDS = 7 * 24 * 60 * 60
_EPHEMERAL_FALLBACK_SECRET: bytes | None = None


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _b64url_decode(encoded: str) -> bytes | None:
    if not isinstance(encoded, str) or not encoded:
        return None
    pad = "=" * ((4 - len(encoded) % 4) % 4)
    try:
        return base64.urlsafe_b64decode(encoded + pad)
    except Exception:
        return None


def _safe_mapping_get(mapping: Any, key: str) -> Any:
    try:
        return mapping.get(key)
    except Exception:
        return None


def resolve_session_secret(
    *,
    secrets_obj: Mapping[str, Any] | Any | None = None,
    secret_file: str | Path | None = None,
) -> bytes:
    """Resolve an HMAC signing key from secrets, environment, or persistent local key file."""
    global _EPHEMERAL_FALLBACK_SECRET

    if secrets_obj is not None:
        direct = _safe_mapping_get(secrets_obj, "THERMOFORGE_SESSION_SECRET")
        if isinstance(direct, str) and direct.strip():
            return hashlib.sha256(direct.strip().encode("utf-8")).digest()
        auth_sec = _safe_mapping_get(secrets_obj, "auth")
        if auth_sec is not None:
            nested = _safe_mapping_get(auth_sec, "session_secret")
            if isinstance(nested, str) and nested.strip():
                return hashlib.sha256(nested.strip().encode("utf-8")).digest()

    env_secret = os.environ.get("THERMOFORGE_SESSION_SECRET", "").strip()
    if env_secret:
        return hashlib.sha256(env_secret.encode("utf-8")).digest()

    key_path = Path(secret_file) if secret_file is not None else _DEFAULT_SECRET_PATH
    try:
        if key_path.is_file():
            existing = key_path.read_text(encoding="utf-8").strip()
            if len(existing) >= 32:
                return hashlib.sha256(existing.encode("utf-8")).digest()
        key_path.parent.mkdir(parents=True, exist_ok=True)
        generated = secrets.token_urlsafe(48)
        key_path.write_text(generated, encoding="utf-8")
        try:
            os.chmod(key_path, 0o600)
        except OSError:
            pass
        return hashlib.sha256(generated.encode("utf-8")).digest()
    except OSError:
        if _EPHEMERAL_FALLBACK_SECRET is None:
            _EPHEMERAL_FALLBACK_SECRET = secrets.token_bytes(32)
        return _EPHEMERAL_FALLBACK_SECRET


def create_session_token(
    *,
    email: str,
    secret: bytes,
    ttl_seconds: int = _DEFAULT_TTL_SECONDS,
    now: float | None = None,
) -> str:
    """Issue a compact HMAC-SHA256 signed session token bound to a normalized email."""
    issued_at = int(time.time() if now is None else now)
    expires_at = issued_at + max(60, int(ttl_seconds))
    payload = {
        "email": str(email).strip().lower(),
        "iat": issued_at,
        "exp": expires_at,
        "v": 1,
    }
    payload_bytes = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    payload_b64 = _b64url_encode(payload_bytes)
    sig = hmac.new(secret, payload_b64.encode("ascii"), hashlib.sha256).digest()
    return f"{payload_b64}.{_b64url_encode(sig)}"


def verify_session_token(
    token: str | None,
    *,
    secret: bytes,
    now: float | None = None,
) -> dict[str, Any] | None:
    """Verify HMAC signature and expiry of a session token; return payload or None."""
    if not isinstance(token, str) or "." not in token:
        return None
    parts = token.strip().split(".", 1)
    if len(parts) != 2:
        return None
    payload_b64, sig_b64 = parts
    if not payload_b64 or not sig_b64:
        return None

    expected_sig = hmac.new(secret, payload_b64.encode("ascii"), hashlib.sha256).digest()
    provided_sig = _b64url_decode(sig_b64)
    if provided_sig is None or not hmac.compare_digest(expected_sig, provided_sig):
        return None

    payload_bytes = _b64url_decode(payload_b64)
    if payload_bytes is None:
        return None
    try:
        payload = json.loads(payload_bytes.decode("utf-8"))
    except Exception:
        return None
    if not isinstance(payload, dict):
        return None

    email = str(payload.get("email", "") or "").strip().lower()
    exp = payload.get("exp")
    if not email or not isinstance(exp, (int, float)):
        return None

    current_ts = time.time() if now is None else float(now)
    if float(exp) <= current_ts:
        return None
    return payload

"""Hybrid account persistence supporting local SQLite and Supabase REST backend."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import os
from pathlib import Path
import sqlite3
from typing import Any, Mapping, Protocol

import requests

from thermoforge.auth.security import hash_password, verify_password
from thermoforge.auth.validation import (
    AuthValidationError,
    normalize_email,
    normalize_nickname_key,
    validate_email,
    validate_nickname,
    validate_password,
)

_DUMMY_HASH = (
    "scrypt$16384$8$1$AAAAAAAAAAAAAAAAAAAAAA==$"
    "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
)
_DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "data" / "auth" / "thermoforge_users.db"
_RESERVED_NICKNAME_OWNERS: dict[str, frozenset[str]] = {
    "the founder": frozenset({"fha92926@gmail.com"}),
}


class AuthError(RuntimeError):
    """Base error raised by the ThermoForge authentication service."""


class DuplicateAccountError(AuthError):
    """Raised when registering with an email that already exists."""


class DuplicateNicknameError(AuthError):
    """Raised when registering with a nickname already claimed or reserved."""


class InvalidCredentialsError(AuthError):
    """Raised when email or password verification fails."""


class AuthStorageError(AuthError):
    """Raised when the configured storage backend cannot complete an operation."""


@dataclass(frozen=True)
class AuthUser:
    """Authenticated ThermoForge user profile."""

    email: str
    nickname: str
    created_at: str
    backend: str
    user_id: str | int | None = None


class UserStoreProtocol(Protocol):
    """Storage backend interface for account creation and lookup."""

    backend_name: str

    def get_by_email(self, email: str) -> dict[str, Any] | None: ...

    def get_by_nickname(self, nickname: str) -> dict[str, Any] | None: ...

    def create_user(
        self, *, email: str, nickname: str, password_hash: str, created_at: str
    ) -> dict[str, Any]: ...

    def touch_last_login(self, email: str, timestamp_iso: str) -> None: ...


class SQLiteUserStore:
    """Local file-backed SQLite user account store."""

    backend_name = "sqlite"

    def __init__(self, db_path: str | Path | None = None) -> None:
        self.db_path = Path(db_path) if db_path is not None else _DEFAULT_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT NOT NULL UNIQUE,
                    nickname TEXT NOT NULL,
                    nickname_lower TEXT,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    last_login_at TEXT
                )
                """
            )
            cols = {row["name"] for row in conn.execute("PRAGMA table_info(users)").fetchall()}
            if "nickname_lower" not in cols:
                conn.execute("ALTER TABLE users ADD COLUMN nickname_lower TEXT")

            rows = conn.execute(
                "SELECT id, nickname, nickname_lower FROM users"
            ).fetchall()
            for r in rows:
                norm = normalize_nickname_key(str(r["nickname"]))
                if r["nickname_lower"] != norm:
                    conn.execute(
                        "UPDATE users SET nickname_lower = ? WHERE id = ?",
                        (norm, r["id"]),
                    )
            try:
                conn.execute(
                    "CREATE UNIQUE INDEX IF NOT EXISTS idx_users_nickname_lower ON users(nickname_lower)"
                )
            except sqlite3.IntegrityError:
                pass
            conn.commit()

    def get_by_email(self, email: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, email, nickname, password_hash, created_at FROM users WHERE email = ? LIMIT 1",
                (email,),
            ).fetchone()
        if row is None:
            return None
        return dict(row)

    def get_by_nickname(self, nickname: str) -> dict[str, Any] | None:
        nick_key = normalize_nickname_key(nickname)
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT id, email, nickname, created_at
                FROM users
                WHERE nickname_lower = ? OR LOWER(TRIM(nickname)) = ?
                LIMIT 1
                """,
                (nick_key, nick_key),
            ).fetchone()
            if row is not None:
                return dict(row)
            all_rows = conn.execute("SELECT id, email, nickname, created_at FROM users").fetchall()
        for item in all_rows:
            if normalize_nickname_key(str(item["nickname"])) == nick_key:
                return dict(item)
        return None

    def create_user(
        self, *, email: str, nickname: str, password_hash: str, created_at: str
    ) -> dict[str, Any]:
        nick_key = normalize_nickname_key(nickname)
        try:
            with self._connect() as conn:
                cur = conn.execute(
                    """
                    INSERT INTO users (email, nickname, nickname_lower, password_hash, created_at, last_login_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (email, nickname, nick_key, password_hash, created_at, created_at),
                )
                conn.commit()
                user_id = cur.lastrowid
        except sqlite3.IntegrityError as exc:
            err_lower = str(exc).lower()
            if "nickname" in err_lower:
                raise DuplicateNicknameError(
                    "This nickname is already taken. Please choose another nickname."
                ) from exc
            raise DuplicateAccountError(
                "An account with this email address is already registered."
            ) from exc
        return {
            "id": user_id,
            "email": email,
            "nickname": nickname,
            "password_hash": password_hash,
            "created_at": created_at,
        }

    def touch_last_login(self, email: str, timestamp_iso: str) -> None:
        try:
            with self._connect() as conn:
                conn.execute(
                    "UPDATE users SET last_login_at = ? WHERE email = ?",
                    (timestamp_iso, email),
                )
                conn.commit()
        except sqlite3.Error:
            pass


class SupabaseUserStore:
    """Supabase PostgREST user account store for persistent Streamlit Cloud storage."""

    backend_name = "supabase"

    def __init__(
        self,
        *,
        url: str,
        api_key: str,
        table: str = "thermoforge_users",
        timeout_s: float = 10.0,
    ) -> None:
        clean_url = url.strip().rstrip("/")
        clean_key = api_key.strip()
        if not clean_url.startswith("http") or not clean_key:
            raise AuthStorageError("Invalid Supabase URL or API key configuration.")
        self.base_rest_url = f"{clean_url}/rest/v1/{table.strip() or 'thermoforge_users'}"
        self.api_key = clean_key
        self.timeout_s = timeout_s

    def _headers(self, *, prefer: str | None = None) -> dict[str, str]:
        headers = {
            "apikey": self.api_key,
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if prefer:
            headers["Prefer"] = prefer
        return headers

    def get_by_email(self, email: str) -> dict[str, Any] | None:
        try:
            resp = requests.get(
                self.base_rest_url,
                headers=self._headers(),
                params={
                    "email": f"eq.{email}",
                    "select": "id,email,nickname,password_hash,created_at",
                    "limit": "1",
                },
                timeout=self.timeout_s,
            )
        except requests.RequestException as exc:
            raise AuthStorageError(
                "Unable to reach cloud user database right now. Please try again."
            ) from exc

        if resp.status_code >= 400:
            raise AuthStorageError(
                f"Cloud database query failed (HTTP {resp.status_code}). Check Supabase table/key setup."
            )
        rows = resp.json()
        if not rows:
            return None
        return dict(rows[0])

    def get_by_nickname(self, nickname: str) -> dict[str, Any] | None:
        nick_key = normalize_nickname_key(nickname)
        escaped = (
            nickname.strip()
            .replace("\\", "\\\\")
            .replace("%", "\\%")
            .replace("_", "\\_")
        )
        try:
            resp = requests.get(
                self.base_rest_url,
                headers=self._headers(),
                params={
                    "nickname": f"ilike.{escaped}",
                    "select": "id,email,nickname,created_at",
                    "limit": "20",
                },
                timeout=self.timeout_s,
            )
        except requests.RequestException as exc:
            raise AuthStorageError(
                "Unable to reach cloud user database right now. Please try again."
            ) from exc

        if resp.status_code >= 400:
            raise AuthStorageError(
                f"Cloud database nickname check failed (HTTP {resp.status_code})."
            )
        rows = resp.json()
        for row in rows:
            if normalize_nickname_key(str(row.get("nickname", ""))) == nick_key:
                return dict(row)
        return None

    def create_user(
        self, *, email: str, nickname: str, password_hash: str, created_at: str
    ) -> dict[str, Any]:
        payload = {
            "email": email,
            "nickname": nickname,
            "password_hash": password_hash,
            "created_at": created_at,
            "last_login_at": created_at,
        }
        try:
            resp = requests.post(
                self.base_rest_url,
                headers=self._headers(prefer="return=representation"),
                json=payload,
                timeout=self.timeout_s,
            )
        except requests.RequestException as exc:
            raise AuthStorageError(
                "Unable to reach cloud user database while creating account."
            ) from exc

        if resp.status_code == 409 or "23505" in resp.text:
            if "nickname" in resp.text.lower():
                raise DuplicateNicknameError(
                    "This nickname is already taken. Please choose another nickname."
                )
            raise DuplicateAccountError(
                "An account with this email address is already registered."
            )
        if resp.status_code >= 400:
            raise AuthStorageError(
                f"Cloud registration failed (HTTP {resp.status_code}). Check Supabase table setup."
            )
        rows = resp.json()
        if isinstance(rows, list) and rows:
            return dict(rows[0])
        return payload

    def touch_last_login(self, email: str, timestamp_iso: str) -> None:
        try:
            requests.patch(
                self.base_rest_url,
                headers=self._headers(),
                params={"email": f"eq.{email}"},
                json={"last_login_at": timestamp_iso},
                timeout=self.timeout_s,
            )
        except requests.RequestException:
            pass


class HybridAuthService:
    """High-level registration and sign-in service decoupled from UI rendering."""

    def __init__(self, store: UserStoreProtocol) -> None:
        self.store = store

    @property
    def backend_name(self) -> str:
        return self.store.backend_name

    def register_user(
        self,
        *,
        email: str,
        nickname: str,
        password: str,
        confirm_password: str | None = None,
    ) -> AuthUser:
        clean_email = validate_email(email)
        clean_nickname = validate_nickname(nickname)
        nick_key = normalize_nickname_key(clean_nickname)

        allowed_owners = _RESERVED_NICKNAME_OWNERS.get(nick_key)
        if allowed_owners is not None and clean_email not in allowed_owners:
            raise DuplicateNicknameError(
                f"The nickname '{clean_nickname}' is reserved. Please choose a different nickname."
            )

        validate_password(password)
        if confirm_password is not None and password != confirm_password:
            raise AuthValidationError("Password confirmation does not match.")

        existing_email = self.store.get_by_email(clean_email)
        if existing_email is not None:
            raise DuplicateAccountError(
                "An account with this email address is already registered."
            )

        existing_nick = self.store.get_by_nickname(clean_nickname)
        if existing_nick is not None:
            raise DuplicateNicknameError(
                "This nickname is already taken. Please choose another nickname."
            )

        now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
        pw_hash = hash_password(password)
        created = self.store.create_user(
            email=clean_email,
            nickname=clean_nickname,
            password_hash=pw_hash,
            created_at=now_iso,
        )
        return AuthUser(
            email=str(created["email"]),
            nickname=str(created["nickname"]),
            created_at=str(created.get("created_at", now_iso)),
            backend=self.backend_name,
            user_id=created.get("id"),
        )

    def authenticate_user(self, *, email: str, password: str) -> AuthUser:
        if not isinstance(email, str) or not email.strip():
            raise AuthValidationError("Please enter your email address.")
        if not isinstance(password, str) or not password:
            raise AuthValidationError("Please enter your password.")

        try:
            clean_email = validate_email(email)
        except AuthValidationError:
            clean_email = normalize_email(email)

        record = self.store.get_by_email(clean_email)
        if record is None:
            verify_password(password, _DUMMY_HASH)
            raise InvalidCredentialsError("Incorrect email address or password.")

        stored_hash = str(record.get("password_hash", ""))
        if not verify_password(password, stored_hash):
            raise InvalidCredentialsError("Incorrect email address or password.")

        now_iso = datetime.now(timezone.utc).isoformat(timespec="seconds")
        self.store.touch_last_login(clean_email, now_iso)
        return AuthUser(
            email=str(record["email"]),
            nickname=str(record["nickname"]),
            created_at=str(record.get("created_at", now_iso)),
            backend=self.backend_name,
            user_id=record.get("id"),
        )


def _safe_mapping_get(mapping: Any, key: str) -> Any:
    try:
        return mapping.get(key)
    except Exception:
        return None


def _extract_supabase_config(secrets: Mapping[str, Any] | Any | None) -> tuple[str, str, str] | None:
    if secrets is not None:
        sb_section = _safe_mapping_get(secrets, "supabase")
        if sb_section is not None:
            url = _safe_mapping_get(sb_section, "url") or _safe_mapping_get(sb_section, "SUPABASE_URL")
            key = (
                _safe_mapping_get(sb_section, "service_role_key")
                or _safe_mapping_get(sb_section, "key")
                or _safe_mapping_get(sb_section, "anon_key")
                or _safe_mapping_get(sb_section, "SUPABASE_KEY")
            )
            table = _safe_mapping_get(sb_section, "table") or "thermoforge_users"
            if url and key:
                return str(url), str(key), str(table)

        top_url = _safe_mapping_get(secrets, "SUPABASE_URL")
        top_key = (
            _safe_mapping_get(secrets, "SUPABASE_SERVICE_ROLE_KEY")
            or _safe_mapping_get(secrets, "SUPABASE_KEY")
        )
        top_table = _safe_mapping_get(secrets, "SUPABASE_USERS_TABLE") or "thermoforge_users"
        if top_url and top_key:
            return str(top_url), str(top_key), str(top_table)

    env_url = os.environ.get("THERMOFORGE_SUPABASE_URL") or os.environ.get("SUPABASE_URL")
    env_key = (
        os.environ.get("THERMOFORGE_SUPABASE_KEY")
        or os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
        or os.environ.get("SUPABASE_KEY")
    )
    env_table = os.environ.get("THERMOFORGE_SUPABASE_TABLE") or "thermoforge_users"
    if env_url and env_key:
        return env_url, env_key, env_table
    return None


def build_auth_service(
    *,
    secrets: Mapping[str, Any] | Any | None = None,
    db_path: str | Path | None = None,
) -> HybridAuthService:
    """Instantiate HybridAuthService with Supabase when configured, else local SQLite."""
    sb_cfg = _extract_supabase_config(secrets)
    if sb_cfg is not None:
        sb_url, sb_key, sb_table = sb_cfg
        return HybridAuthService(
            SupabaseUserStore(url=sb_url, api_key=sb_key, table=sb_table)
        )

    env_db_path = os.environ.get("THERMOFORGE_AUTH_DB_PATH")
    resolved_path = db_path or env_db_path or _DEFAULT_DB_PATH
    return HybridAuthService(SQLiteUserStore(resolved_path))

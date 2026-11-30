"""Unit and integration tests for ThermoForge registration and authentication."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest
import requests

from thermoforge.auth import (
    AuthValidationError,
    DuplicateAccountError,
    HybridAuthService,
    InvalidCredentialsError,
    SQLiteUserStore,
    SupabaseUserStore,
    build_auth_service,
    check_password_rules,
    hash_password,
    validate_email,
    validate_nickname,
    validate_password,
    verify_password,
)


def test_email_and_nickname_validation():
    assert validate_email("  Fatur.Engineer@Untirta.AC.ID ") == "fatur.engineer@untirta.ac.id"
    assert validate_nickname("  Fatur   Metallurgy ") == "Fatur Metallurgy"

    for bad_email in ("", "invalid", "foo@bar", "a b@test.com", "a..b@test.com", "@test.com"):
        with pytest.raises(AuthValidationError):
            validate_email(bad_email)

    for bad_nick in ("", "A", "x" * 33, "<script>", "bad\nnick"):
        with pytest.raises(AuthValidationError):
            validate_nickname(bad_nick)


def test_password_policy_requires_min_8_letters_digits_and_symbols():
    validate_password("Forge2026!")
    validate_password("a1@bcdef")

    rules = check_password_rules("Forge2026!")
    assert all(rules.values())

    invalid_cases = [
        "",              # empty
        "Abc12!",        # < 8 chars
        "12345678!",     # no letters
        "Abcdefgh!",     # no digits
        "Abcdefg1",      # no symbols
        "Forge 2026!",   # contains space
    ]
    for pwd in invalid_cases:
        with pytest.raises(AuthValidationError):
            validate_password(pwd)


def test_scrypt_hashing_and_verification():
    hashed = hash_password("Thermo#2026")
    assert hashed.startswith("scrypt$16384$8$1$")
    assert verify_password("Thermo#2026", hashed) is True
    assert verify_password("Thermo#2025", hashed) is False
    assert verify_password("Thermo#2026", "corrupted$hash") is False


def test_sqlite_hybrid_register_duplicate_and_login(tmp_path: Path):
    db_file = tmp_path / "users.db"
    service = HybridAuthService(SQLiteUserStore(db_file))
    assert service.backend_name == "sqlite"

    user = service.register_user(
        email="User.One@Example.com",
        nickname="SteelMaker",
        password="Blast#2026",
        confirm_password="Blast#2026",
    )
    assert user.email == "user.one@example.com"
    assert user.nickname == "SteelMaker"
    assert user.backend == "sqlite"

    # Mismatched password confirmation rejected cleanly
    with pytest.raises(AuthValidationError):
        service.register_user(
            email="other@example.com",
            nickname="OtherUser",
            password="Blast#2026",
            confirm_password="Blast#2027",
        )

    # Duplicate email (case-insensitive) blocked cleanly
    with pytest.raises(DuplicateAccountError):
        service.register_user(
            email="user.one@example.com",
            nickname="AnotherNick",
            password="Blast#2026",
            confirm_password="Blast#2026",
        )

    # Login succeeds with valid credentials (even mixed-case email)
    authed = service.authenticate_user(email="USER.ONE@example.com", password="Blast#2026")
    assert authed.email == "user.one@example.com"
    assert authed.nickname == "SteelMaker"

    # Wrong password or unknown email raises InvalidCredentialsError
    with pytest.raises(InvalidCredentialsError):
        service.authenticate_user(email="user.one@example.com", password="Wrong#2026")
    with pytest.raises(InvalidCredentialsError):
        service.authenticate_user(email="nobody@example.com", password="Blast#2026")


def test_build_auth_service_routing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_KEY", raising=False)
    monkeypatch.delenv("THERMOFORGE_SUPABASE_URL", raising=False)
    monkeypatch.delenv("THERMOFORGE_SUPABASE_KEY", raising=False)
    monkeypatch.setenv("THERMOFORGE_AUTH_DB_PATH", str(tmp_path / "env_fallback.db"))

    local_svc = build_auth_service(secrets={})
    assert local_svc.backend_name == "sqlite"

    sb_secrets = {
        "supabase": {
            "url": "https://demo-project.supabase.co",
            "service_role_key": "sb-secret-test-key",
            "table": "thermoforge_users",
        }
    }
    cloud_svc = build_auth_service(secrets=sb_secrets)
    assert cloud_svc.backend_name == "supabase"
    assert isinstance(cloud_svc.store, SupabaseUserStore)


def test_supabase_user_store_rest_flow(monkeypatch: pytest.MonkeyPatch):
    records: list[dict[str, str | int]] = []

    def fake_get(url, headers=None, params=None, timeout=10):
        email_filter = (params or {}).get("email", "")
        target_email = email_filter.removeprefix("eq.")
        matched = [r for r in records if r["email"] == target_email]
        return SimpleNamespace(status_code=200, text="[]", json=lambda: matched)

    def fake_post(url, headers=None, json=None, timeout=10):
        if any(r["email"] == json["email"] for r in records):
            return SimpleNamespace(status_code=409, text='{"code":"23505"}', json=lambda: {})
        row = {"id": len(records) + 1, **json}
        records.append(row)
        return SimpleNamespace(status_code=201, text="[]", json=lambda: [row])

    def fake_patch(url, headers=None, params=None, json=None, timeout=10):
        return SimpleNamespace(status_code=204, text="", json=lambda: [])

    monkeypatch.setattr(requests, "get", fake_get)
    monkeypatch.setattr(requests, "post", fake_post)
    monkeypatch.setattr(requests, "patch", fake_patch)

    store = SupabaseUserStore(url="https://demo.supabase.co", api_key="secret-key")
    svc = HybridAuthService(store)

    created = svc.register_user(
        email="Cloud@ThermoForge.dev",
        nickname="CloudEng",
        password="Cloud#2026",
        confirm_password="Cloud#2026",
    )
    assert created.backend == "supabase"
    assert created.email == "cloud@thermoforge.dev"

    logged_in = svc.authenticate_user(email="cloud@thermoforge.dev", password="Cloud#2026")
    assert logged_in.nickname == "CloudEng"

    with pytest.raises(DuplicateAccountError):
        svc.register_user(
            email="cloud@thermoforge.dev",
            nickname="Dup",
            password="Cloud#2026",
            confirm_password="Cloud#2026",
        )

"""Input validation rules for email, custom nickname, and strong password policies."""

from __future__ import annotations

import re

PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128
NICKNAME_MIN_LENGTH = 2
NICKNAME_MAX_LENGTH = 32

_EMAIL_RE = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$"
)


class AuthValidationError(ValueError):
    """Raised when registration or login inputs fail validation rules."""


def normalize_email(email: str) -> str:
    """Normalize an email address for canonical lookup and storage."""
    if not isinstance(email, str):
        raise AuthValidationError("Email must be a text string.")
    return email.strip().lower()


def validate_email(email: str) -> str:
    """Validate and normalize an email address."""
    cleaned = normalize_email(email)
    if not cleaned:
        raise AuthValidationError("Email address is required.")
    if len(cleaned) > 254 or ".." in cleaned:
        raise AuthValidationError("Please enter a valid email address.")
    local_part, _, domain_part = cleaned.partition("@")
    if not local_part or len(local_part) > 64 or not domain_part:
        raise AuthValidationError("Please enter a valid email address.")
    tld = domain_part.rsplit(".", 1)[-1]
    if len(tld) < 2 or not _EMAIL_RE.match(cleaned):
        raise AuthValidationError("Please enter a valid email address (for example: name@domain.com).")
    return cleaned


def normalize_nickname_key(nickname: str) -> str:
    """Normalize a display nickname into a canonical case-insensitive uniqueness key."""
    if not isinstance(nickname, str):
        raise AuthValidationError("Nickname must be a text string.")
    return " ".join(nickname.strip().split()).lower()


def validate_nickname(nickname: str) -> str:
    """Validate a custom user display nickname."""
    if not isinstance(nickname, str):
        raise AuthValidationError("Nickname must be a text string.")
    if any(ord(ch) < 32 or ch in "<>" for ch in nickname):
        raise AuthValidationError("Nickname contains unsupported control or bracket characters.")
    cleaned = " ".join(nickname.strip().split())
    if len(cleaned) < NICKNAME_MIN_LENGTH:
        raise AuthValidationError(
            f"Nickname must be at least {NICKNAME_MIN_LENGTH} characters long."
        )
    if len(cleaned) > NICKNAME_MAX_LENGTH:
        raise AuthValidationError(
            f"Nickname must not exceed {NICKNAME_MAX_LENGTH} characters."
        )
    return cleaned


def check_password_rules(password: str) -> dict[str, bool]:
    """Return granular pass/fail flags for the ThermoForge password policy.

    Rules:
    - Minimum 8 characters (up to 128)
    - No whitespace characters
    - At least one alphabetic letter
    - At least one numeric digit
    - At least one symbol / special character (non-alphanumeric, non-whitespace)
    """
    if not isinstance(password, str):
        return {
            "min_length": False,
            "max_length": False,
            "no_whitespace": False,
            "has_letter": False,
            "has_digit": False,
            "has_symbol": False,
        }
    return {
        "min_length": len(password) >= PASSWORD_MIN_LENGTH,
        "max_length": len(password) <= PASSWORD_MAX_LENGTH,
        "no_whitespace": not any(ch.isspace() for ch in password),
        "has_letter": any(ch.isalpha() for ch in password),
        "has_digit": any(ch.isdigit() for ch in password),
        "has_symbol": any((not ch.isalnum()) and (not ch.isspace()) for ch in password),
    }


def validate_password(password: str) -> None:
    """Enforce >= 8 chars with letters, numbers, and symbols/special characters."""
    if not isinstance(password, str) or not password:
        raise AuthValidationError("Password is required.")
    rules = check_password_rules(password)
    if not rules["max_length"]:
        raise AuthValidationError(f"Password must not exceed {PASSWORD_MAX_LENGTH} characters.")
    if not rules["no_whitespace"]:
        raise AuthValidationError("Password must not contain spaces or whitespace.")

    missing: list[str] = []
    if not rules["min_length"]:
        missing.append(f"at least {PASSWORD_MIN_LENGTH} characters")
    if not rules["has_letter"]:
        missing.append("at least one letter (A-Z / a-z)")
    if not rules["has_digit"]:
        missing.append("at least one number (0-9)")
    if not rules["has_symbol"]:
        missing.append("at least one symbol (such as ! @ # $ % & *)")

    if missing:
        raise AuthValidationError("Password must include " + ", ".join(missing) + ".")

"""Authentication, input validation, and hybrid persistence for ThermoForge."""

from thermoforge.auth.security import (
    hash_password,
    verify_password,
)
from thermoforge.auth.store import (
    AuthError,
    AuthUser,
    DuplicateAccountError,
    DuplicateNicknameError,
    HybridAuthService,
    InvalidCredentialsError,
    SQLiteUserStore,
    SupabaseUserStore,
    build_auth_service,
)
from thermoforge.auth.validation import (
    AuthValidationError,
    PASSWORD_MIN_LENGTH,
    check_password_rules,
    normalize_email,
    normalize_nickname_key,
    validate_email,
    validate_nickname,
    validate_password,
)

__all__ = [
    "AuthError",
    "AuthUser",
    "AuthValidationError",
    "DuplicateAccountError",
    "DuplicateNicknameError",
    "HybridAuthService",
    "InvalidCredentialsError",
    "PASSWORD_MIN_LENGTH",
    "SQLiteUserStore",
    "SupabaseUserStore",
    "build_auth_service",
    "check_password_rules",
    "hash_password",
    "normalize_email",
    "normalize_nickname_key",
    "validate_email",
    "validate_nickname",
    "validate_password",
    "verify_password",
]


"""Authentication service for registration, login, and password hashing."""

import hashlib
import hmac
import os
import re

import psycopg2

from database.db import create_user, get_user_by_email

_HASH_SCHEME = "pbkdf2_sha256"
_HASH_ALGORITHM = "sha256"
_HASH_ITERATIONS = 260_000
_SALT_BYTES = 16

_EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
)


def validate_email(email: str) -> str:
    normalized = email.strip().lower()
    if not normalized or not _EMAIL_PATTERN.match(normalized):
        raise ValueError("Please enter a valid email address.")
    return normalized


def validate_password(password: str) -> None:
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long.")
    if not any(ch.isalpha() for ch in password) or not any(ch.isdigit() for ch in password):
        raise ValueError("Password must include at least one letter and one number.")


def hash_password(password: str) -> str:
    salt = os.urandom(_SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        _HASH_ALGORITHM,
        password.encode("utf-8"),
        salt,
        _HASH_ITERATIONS,
    )
    return f"{_HASH_SCHEME}${_HASH_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        scheme, iter_str, salt_hex, digest_hex = stored_hash.split("$", 3)
        if scheme != _HASH_SCHEME:
            return False
        iterations = int(iter_str)
        salt = bytes.fromhex(salt_hex)
        expected_digest = bytes.fromhex(digest_hex)
    except (ValueError, TypeError):
        return False

    candidate_digest = hashlib.pbkdf2_hmac(
        _HASH_ALGORITHM,
        password.encode("utf-8"),
        salt,
        iterations,
    )
    return hmac.compare_digest(candidate_digest, expected_digest)


def _public_user(user_row: dict) -> dict:
    return {
        "id": user_row["id"],
        "full_name": user_row["full_name"],
        "email": user_row["email"],
        "created_at": user_row["created_at"],
    }


def register_user(
    full_name: str,
    email: str,
    password: str,
    confirm_password: str,
) -> dict:
    cleaned_name = full_name.strip()
    if len(cleaned_name) < 2:
        raise ValueError("Full name must be at least 2 characters long.")

    normalized_email = validate_email(email)

    if not password:
        raise ValueError("Please enter a password.")
    if password != confirm_password:
        raise ValueError("Passwords do not match.")

    validate_password(password)

    if get_user_by_email(normalized_email) is not None:
        raise ValueError(
            "An account with this email already exists. Please sign in."
        )

    password_hash = hash_password(password)

    try:
        return create_user(
            full_name=cleaned_name,
            email=normalized_email,
            password_hash=password_hash,
        )
    except psycopg2.errors.UniqueViolation as exc:
        raise ValueError(
            "An account with this email already exists. Please sign in."
        ) from exc


def authenticate_user(email: str, password: str) -> dict:
    normalized_email = validate_email(email)

    if not password:
        raise ValueError("Please enter your password.")

    user = get_user_by_email(normalized_email)

    if user is None or not verify_password(password, user["password_hash"]):
        raise ValueError("Invalid email or password.")

    return _public_user(user)

"""Unit tests for password hashing, JWT, and GitHub-token encryption."""

from __future__ import annotations

import time

import pytest

from app.core.security import (
    TokenError,
    create_access_token,
    decode_token,
    decrypt_github_token,
    encrypt_github_token,
    hash_password,
    verify_password,
)


def test_password_roundtrip() -> None:
    hashed = hash_password("correct horse battery staple")
    assert hashed != "correct horse battery staple"
    assert verify_password("correct horse battery staple", hashed)
    assert not verify_password("wrong password", hashed)


def test_jwt_roundtrip() -> None:
    token = create_access_token("user-123", extra_claims={"role": "member"})
    payload = decode_token(token)
    assert payload["sub"] == "user-123"
    assert payload["role"] == "member"
    assert payload["type"] == "access"
    assert payload["exp"] > time.time()


def test_jwt_rejects_tampering() -> None:
    token = create_access_token("user-123")
    tampered = token[:-4] + ("A" * 4 if token[-1] != "A" else "B" * 4)
    with pytest.raises(TokenError):
        decode_token(tampered)


def test_github_token_encryption_roundtrip() -> None:
    plain = "ghp_abcdefghijklmnopqrstuvwxyz0123456789"
    cipher = encrypt_github_token(plain)
    assert cipher != plain
    assert decrypt_github_token(cipher) == plain


def test_github_token_decrypt_rejects_garbage() -> None:
    with pytest.raises(ValueError):
        decrypt_github_token("not-a-real-fernet-token")

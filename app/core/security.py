"""Authentication & crypto primitives.

Provides:
    - password hashing (passlib / bcrypt)
    - JWT encode/decode
    - symmetric encryption for GitHub PATs (Fernet / AES-128-CBC+HMAC)

GitHub tokens MUST never be stored in plaintext. See `encrypt_github_token`
and `decrypt_github_token`.
"""

from __future__ import annotations

import base64
from datetime import UTC, datetime, timedelta
from typing import Any

from cryptography.fernet import Fernet, InvalidToken
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

_pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ---------- Passwords ----------


def hash_password(plain: str) -> str:
    return _pwd_ctx.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    return _pwd_ctx.verify(plain, hashed)


# ---------- JWT ----------


class TokenError(Exception):
    """Raised when a JWT cannot be decoded or has expired."""


def create_access_token(
    subject: str | int,
    extra_claims: dict[str, Any] | None = None,
    expires_in: timedelta | None = None,
) -> str:
    now = datetime.now(tz=UTC)
    exp = now + (expires_in or timedelta(minutes=settings.jwt_access_ttl_minutes))
    payload: dict[str, Any] = {
        "sub": str(subject),
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
        "type": "access",
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> dict[str, Any]:
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except JWTError as exc:  # expired, invalid signature, malformed, etc.
        raise TokenError(str(exc)) from exc


# ---------- GitHub token encryption ----------


def _fernet() -> Fernet:
    key = settings.github_token_encryption_key.encode("utf-8")
    # Accept either a url-safe Fernet key or a raw 32-byte secret.
    try:
        return Fernet(key)
    except (ValueError, TypeError):
        padded = base64.urlsafe_b64encode(key.ljust(32, b"\0")[:32])
        return Fernet(padded)


def encrypt_github_token(plain: str) -> str:
    return _fernet().encrypt(plain.encode("utf-8")).decode("utf-8")


def decrypt_github_token(cipher: str) -> str:
    try:
        return _fernet().decrypt(cipher.encode("utf-8")).decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("Invalid or tampered GitHub token ciphertext") from exc

"""Shared pytest fixtures.

We keep Phase-A tests at the unit level — they exercise FastAPI wiring and
pure-Python primitives (JWT, password hashing, GitHub-token encryption) with
the DB and Redis dependencies stubbed out. Integration tests that hit
Postgres/Redis land in Phase J.
"""

from __future__ import annotations

import os

# Force a deterministic, local-only settings context before anything imports
# `app.core.config`. This guarantees the test suite never tries to reach a
# real Postgres / Redis / Ollama instance during unit tests.
os.environ.setdefault("ENV", "test")
os.environ.setdefault("JWT_SECRET", "test-secret-please-change")
os.environ.setdefault(
    "GITHUB_TOKEN_ENCRYPTION_KEY",
    "0123456789abcdef0123456789abcdef",
)
os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://t:t@localhost:5432/t")
os.environ.setdefault("DATABASE_URL_SYNC", "postgresql+psycopg://t:t@localhost:5432/t")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")

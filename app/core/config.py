"""Application configuration loaded from environment variables.

All config is centralised here via `pydantic-settings`. Modules should import
`settings` (a singleton `Settings` instance) rather than reading env vars
directly — this keeps env access testable and strongly-typed.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---------- Core ----------
    env: Literal["development", "test", "production"] = "development"
    log_level: str = "INFO"
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # ---------- Database ----------
    database_url: str = Field(
        default="postgresql+asyncpg://agentpm:agentpm@db:5432/agentpm",
        description="Async SQLAlchemy URL used by the application.",
    )
    database_url_sync: str = Field(
        default="postgresql+psycopg://agentpm:agentpm@db:5432/agentpm",
        description="Sync SQLAlchemy URL used by Alembic migrations.",
    )

    # ---------- Redis ----------
    redis_url: str = "redis://redis:6379/0"

    # ---------- Celery ----------
    celery_broker_url: str = "redis://redis:6379/1"
    celery_result_backend: str = "redis://redis:6379/2"

    # ---------- Ollama ----------
    ollama_base_url: str = "http://ollama:11434"
    ollama_model: str = "llama3.1:8b"
    ollama_timeout_seconds: float = 120.0

    # ---------- Security ----------
    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    jwt_access_ttl_minutes: int = 60
    github_token_encryption_key: str = "change-me"

    # ---------- CORS ----------
    cors_origins: str = "http://localhost:5173,http://localhost:8080"

    # ---------- Frontend ----------
    frontend_base_url: str = "http://localhost:8080"

    @field_validator("log_level")
    @classmethod
    def _upper(cls, v: str) -> str:
        return v.upper()

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_production(self) -> bool:
        return self.env == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached `Settings` instance."""
    return Settings()


settings = get_settings()

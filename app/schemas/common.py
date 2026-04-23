"""Shared response models."""

from __future__ import annotations

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(..., examples=["ok"])
    version: str
    env: str
    db: str = Field(..., description="'ok' if the DB connection is healthy.")
    redis: str = Field(..., description="'ok' if Redis responds to PING.")

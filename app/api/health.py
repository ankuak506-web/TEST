"""Liveness / readiness probe."""

from __future__ import annotations

import redis.asyncio as redis_async
from fastapi import APIRouter
from sqlalchemy import text

from app import __version__
from app.core.config import settings
from app.db import async_engine
from app.schemas import HealthResponse

router = APIRouter(tags=["health"])


async def _check_db() -> str:
    try:
        async with async_engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return "ok"
    except Exception as exc:  # pragma: no cover - exercised in integration tests
        return f"error: {exc.__class__.__name__}"


async def _check_redis() -> str:
    client: redis_async.Redis | None = None
    try:
        client = redis_async.from_url(settings.redis_url, decode_responses=True)
        pong = await client.ping()
        return "ok" if pong else "error: no-pong"
    except Exception as exc:  # pragma: no cover
        return f"error: {exc.__class__.__name__}"
    finally:
        if client is not None:
            await client.aclose()


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        version=__version__,
        env=settings.env,
        db=await _check_db(),
        redis=await _check_redis(),
    )

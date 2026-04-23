"""Root v1 API router — aggregates all feature routers."""

from __future__ import annotations

from fastapi import APIRouter

from app.api import auth, health

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(auth.router)

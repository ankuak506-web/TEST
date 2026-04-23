"""Smoke tests for FastAPI app construction and route registration."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import create_app


def test_app_instantiates() -> None:
    app = create_app()
    assert app.title == "AgentPM"


def test_openapi_exposes_expected_routes() -> None:
    app = create_app()
    with TestClient(app) as client:
        spec = client.get("/openapi.json").json()

    paths = spec["paths"]
    assert "/api/v1/health" in paths
    assert "/api/v1/auth/register" in paths
    assert "/api/v1/auth/login" in paths
    assert "/api/v1/auth/me" in paths


def test_me_requires_auth() -> None:
    app = create_app()
    with TestClient(app) as client:
        resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401

"""Celery application.

Phase A registers the app so the compose `worker` / `beat` services can start,
but defines no tasks. The scheduler and task modules are populated in Phase G.
"""

from __future__ import annotations

from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "agentpm",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[],  # populated in Phase G
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)


@celery_app.task(name="agentpm.ping")
def ping() -> str:
    """Smoke-test task used to verify broker connectivity."""
    return "pong"

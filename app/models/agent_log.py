"""Append-only log of agent activity.

Every PLAN / EXECUTE / OBSERVE / REFLECT / REPLAN step emitted by an agent is
logged here. Used for debugging, the Live Agent Feed on the dashboard, and
for reconstructing RL trajectories.
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.project import Project


class AgentLog(Base, TimestampMixin):
    __tablename__ = "agent_log"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    agent: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    # One of: plan, execute, observe, reflect, replan, emit, error.
    phase: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    payload: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    project: Mapped[Project | None] = relationship(back_populates="agent_logs")

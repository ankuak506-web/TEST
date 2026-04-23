"""Checkpoints — the human-approval gate.

Every structural decision proposed by an agent is persisted as a Checkpoint
before it is applied. Only the Reflection Engine promotes a checkpoint's
payload to the real tables, and only after the user confirms.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Enum as SAEnum

from app.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.project import Project


class CheckpointStatus(StrEnum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    REVISED = "revised"
    REJECTED = "rejected"
    APPLIED = "applied"
    FAILED = "failed"


class Checkpoint(Base, TimestampMixin):
    __tablename__ = "checkpoints"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    project_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Which agent proposed this decision.
    agent: Mapped[str] = mapped_column(String(64), nullable=False)
    # Short machine-readable tag: e.g. "reassign", "extend", "split".
    kind: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    reasoning: Mapped[str] = mapped_column(Text, nullable=False)

    # The proposed change set — applied verbatim if confirmed.
    proposal: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    # The user-supplied revision (populated when status == REVISED).
    revision: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    status: Mapped[CheckpointStatus] = mapped_column(
        SAEnum(CheckpointStatus, name="checkpoint_status", native_enum=False, length=32),
        default=CheckpointStatus.PENDING,
        nullable=False,
        index=True,
    )
    decided_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    applied_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    project: Mapped[Project] = relationship(back_populates="checkpoints")

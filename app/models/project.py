"""Projects owned by users; the root of the task DAG."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Enum as SAEnum

from app.db.base import Base, TimestampMixin
from app.models.enums import ProjectStatus

if TYPE_CHECKING:
    from app.models.agent_log import AgentLog
    from app.models.checkpoint import Checkpoint
    from app.models.member import Member
    from app.models.rl_transition import RLTransition
    from app.models.task import Task
    from app.models.user import User


class Project(Base, TimestampMixin):
    __tablename__ = "projects"

    id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    owner_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    idea: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[ProjectStatus] = mapped_column(
        SAEnum(ProjectStatus, name="project_status", native_enum=False, length=32),
        default=ProjectStatus.DRAFT,
        nullable=False,
    )

    # Planned start / end of the project, set by the Deadline Allocator.
    start_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # GitHub repository this project maps to.
    github_repo_full_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    # Encrypted via `app.core.security.encrypt_github_token`.
    github_token_encrypted: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Free-form config (feature flags, override weights, etc.).
    config: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    owner: Mapped[User] = relationship(back_populates="projects")
    members: Mapped[list[Member]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    tasks: Mapped[list[Task]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    checkpoints: Mapped[list[Checkpoint]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    agent_logs: Mapped[list[AgentLog]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    rl_transitions: Mapped[list[RLTransition]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )

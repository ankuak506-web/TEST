"""Team members participating in a project.

Distinct from `User`: a `Member` represents a person on a student team and may
exist without a corresponding application account. Skills are extracted from
their resume by the Resume Analyzer agent.
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Enum as SAEnum

from app.db.base import Base, TimestampMixin
from app.models.enums import MemberRole

if TYPE_CHECKING:
    from app.models.project import Project
    from app.models.task import Task


class Member(Base, TimestampMixin):
    __tablename__ = "members"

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

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    github_username: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    role: Mapped[MemberRole] = mapped_column(
        SAEnum(MemberRole, name="member_role", native_enum=False, length=32),
        default=MemberRole.DEVELOPER,
        nullable=False,
    )

    # Raw resume text (parsed upstream).
    resume_text: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Skills extracted by the Resume Analyzer. List of normalized tags.
    skills: Mapped[list[str]] = mapped_column(
        ARRAY(String(64)),
        default=list,
        nullable=False,
    )

    # Skill-level proficiency scores, keyed by skill tag (0.0 - 1.0).
    skill_scores: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    # Productivity estimate maintained by the Kalman Filter (hours of work / day).
    productivity: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)

    project: Mapped[Project] = relationship(back_populates="members")
    assigned_tasks: Mapped[list[Task]] = relationship(back_populates="assignee")

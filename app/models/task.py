"""Tasks form a DAG per project.

Dependencies are materialised in `task_dependencies` rather than stored as a
column so that cycle detection (Kahn's algorithm) and graph queries can be
run at the SQL layer when needed.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    PrimaryKeyConstraint,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Enum as SAEnum

from app.db.base import Base, TimestampMixin
from app.models.enums import TaskComplexity, TaskStatus

if TYPE_CHECKING:
    from app.models.member import Member
    from app.models.project import Project


class Task(Base, TimestampMixin):
    __tablename__ = "tasks"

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
    assignee_id: Mapped[uuid.UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("members.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    # Acceptance criteria are a list of testable statements.
    acceptance_criteria: Mapped[list[str]] = mapped_column(
        ARRAY(Text),
        default=list,
        nullable=False,
    )
    required_skills: Mapped[list[str]] = mapped_column(
        ARRAY(String(64)),
        default=list,
        nullable=False,
    )

    complexity: Mapped[TaskComplexity] = mapped_column(
        SAEnum(TaskComplexity, name="task_complexity", native_enum=False, length=32),
        default=TaskComplexity.MEDIUM,
        nullable=False,
    )
    estimated_hours: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    status: Mapped[TaskStatus] = mapped_column(
        SAEnum(TaskStatus, name="task_status", native_enum=False, length=32),
        default=TaskStatus.PENDING,
        nullable=False,
        index=True,
    )

    start_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # Completion score computed by the Progress Evaluator (0.0 - 1.0).
    completion_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Number of REPLAN cycles the owning agent has already consumed (max 3).
    replan_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Free-form metadata: GitHub hints (paths, functions), LLM reasoning traces, etc.
    meta: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    __table_args__ = (
        CheckConstraint("completion_score >= 0.0 AND completion_score <= 1.0",
                        name="completion_score_range"),
        CheckConstraint("estimated_hours >= 0.0", name="estimated_hours_nonneg"),
        CheckConstraint("replan_count >= 0 AND replan_count <= 3",
                        name="replan_count_bounds"),
    )

    project: Mapped[Project] = relationship(back_populates="tasks")
    assignee: Mapped[Member | None] = relationship(back_populates="assigned_tasks")

    # DAG edges: this task depends on `dependencies`, and is depended on by `dependents`.
    dependencies: Mapped[list[Task]] = relationship(
        "Task",
        secondary="task_dependencies",
        primaryjoin="Task.id==TaskDependency.task_id",
        secondaryjoin="Task.id==TaskDependency.depends_on_id",
        backref="dependents",
    )


class TaskDependency(Base):
    """Association table for the task DAG (task -> depends_on)."""

    __tablename__ = "task_dependencies"

    task_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("tasks.id", ondelete="CASCADE"),
        nullable=False,
    )
    depends_on_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("tasks.id", ondelete="CASCADE"),
        nullable=False,
    )

    __table_args__ = (
        PrimaryKeyConstraint("task_id", "depends_on_id", name="pk_task_dependencies"),
        CheckConstraint("task_id <> depends_on_id", name="no_self_dependency"),
    )

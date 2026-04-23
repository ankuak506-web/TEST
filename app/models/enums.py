"""Shared enum types used across models."""

from __future__ import annotations

from enum import StrEnum


class UserRole(StrEnum):
    ADMIN = "admin"
    MANAGER = "manager"
    MEMBER = "member"


class ProjectStatus(StrEnum):
    DRAFT = "draft"
    PLANNING = "planning"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class MemberRole(StrEnum):
    LEAD = "lead"
    DEVELOPER = "developer"
    DESIGNER = "designer"
    QA = "qa"
    ANALYST = "analyst"
    OTHER = "other"


class TaskStatus(StrEnum):
    PENDING = "pending"
    READY = "ready"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    BLOCKED = "blocked"
    DONE = "done"
    CANCELLED = "cancelled"


class TaskComplexity(StrEnum):
    TRIVIAL = "trivial"
    SIMPLE = "simple"
    MEDIUM = "medium"
    COMPLEX = "complex"
    EPIC = "epic"


class AgentAction(StrEnum):
    """Actions emitted by the Optimizer / RL agent."""

    NO_OP = "no_op"
    REASSIGN = "reassign"
    EXTEND = "extend"
    SPLIT = "split"
    MERGE = "merge"
    ESCALATE = "escalate"

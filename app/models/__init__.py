"""SQLAlchemy 2.0 ORM models.

Importing this package eagerly registers every model on `Base.metadata`,
which is what Alembic autogenerate expects.
"""

from app.db.base import Base
from app.models.agent_log import AgentLog
from app.models.checkpoint import Checkpoint, CheckpointStatus
from app.models.enums import (
    AgentAction,
    MemberRole,
    ProjectStatus,
    TaskComplexity,
    TaskStatus,
    UserRole,
)
from app.models.member import Member
from app.models.project import Project
from app.models.rl_transition import RLTransition
from app.models.task import Task, TaskDependency
from app.models.user import User

__all__ = [
    "Base",
    "AgentAction",
    "AgentLog",
    "Checkpoint",
    "CheckpointStatus",
    "Member",
    "MemberRole",
    "Project",
    "ProjectStatus",
    "RLTransition",
    "Task",
    "TaskComplexity",
    "TaskDependency",
    "TaskStatus",
    "User",
    "UserRole",
]

"""Reinforcement learning transitions.

Each row is one (s, a, r, s') tuple produced by the Optimizer. PPO rollouts
are assembled by querying this table. JSONB is used for all state / action
payloads to keep the schema stable as the state representation evolves.
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Float, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Enum as SAEnum

from app.db.base import Base, TimestampMixin
from app.models.enums import AgentAction

if TYPE_CHECKING:
    from app.models.project import Project


class RLTransition(Base, TimestampMixin):
    __tablename__ = "rl_transitions"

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

    # Serialised state / next-state vectors and metadata.
    state: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    next_state: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    action: Mapped[AgentAction] = mapped_column(
        SAEnum(AgentAction, name="agent_action", native_enum=False, length=32),
        nullable=False,
    )
    action_params: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    # Log probability at sample time, plus value estimate — needed for PPO.
    log_prob: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    value: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    reward: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    done: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    project: Mapped[Project] = relationship(back_populates="rl_transitions")

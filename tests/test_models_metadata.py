"""Verify that every expected table is registered on `Base.metadata`.

This catches the common regression where a model file is created but not
imported from `app.models.__init__`, which would silently break Alembic
autogenerate.
"""

from __future__ import annotations

from app.models import Base

EXPECTED_TABLES = {
    "users",
    "projects",
    "members",
    "tasks",
    "task_dependencies",
    "checkpoints",
    "agent_log",
    "rl_transitions",
}


def test_all_tables_registered() -> None:
    actual = set(Base.metadata.tables.keys())
    missing = EXPECTED_TABLES - actual
    assert not missing, f"Missing tables on Base.metadata: {missing}"

# AgentPM

Multi-Agent Collaborative Project Management System for student teams.

AgentPM ingests team resumes and a project idea, extracts skills, breaks the project
into a DAG of executable tasks, assigns them to members, monitors GitHub activity,
evaluates whether code actually satisfies acceptance criteria, and continuously
optimizes the plan via an ML decision system (PPO + Bayesian + Kalman + GP + MAML).

> AgentPM outputs **tasks, decisions, and insights** — it does **not** generate
> project code.

## Tech stack

- **Backend:** FastAPI (Python 3.11), PostgreSQL 15, Redis 7, SQLAlchemy 2.0 + Alembic, Celery + celery-beat
- **LLM:** Local-only Ollama (`llama3.1:8b`) via `httpx`, JSON-only output
- **Frontend:** STATIC HTML5 + CSS3 + Vanilla JS (ES modules) — no framework, no build step
- **Orchestration:** Custom Redis Streams (multi-stream), event-driven DAG executor

## Build phases

The system is built in phases. Each phase is a separate PR.

| Phase | Scope                                                 | Status |
| ----- | ----------------------------------------------------- | ------ |
| A     | Scaffold (Docker, DB, FastAPI skeleton, models, auth) | this PR |
| B     | Local LLM client (Ollama, JSON-only)                  | —      |
| C     | Orchestration (Redis Streams, DAG executor)           | —      |
| D     | Agents (10 agents, PLAN→EXECUTE→OBSERVE→REFLECT)      | —      |
| E     | Onboarding pipeline                                   | —      |
| F     | ML (PPO, Bayesian, Kalman, GP, MAML)                  | —      |
| G     | Runtime (Celery schedulers, WebSocket)                | —      |
| H     | Optimization + GitHub validation                      | —      |
| I     | Static frontend                                       | —      |
| J     | Testing                                               | —      |

## Quick start (Phase A)

```bash
cp .env.example .env
docker compose up -d db redis
docker compose run --rm api alembic upgrade head
docker compose up api
# API: http://localhost:8000/api/v1/health
# Docs: http://localhost:8000/docs
```

Run tests locally:

```bash
pip install -e '.[dev]'
pytest -q
```

## Repository layout

```
app/                    FastAPI application
  api/                  HTTP routes (v1)
  core/                 config, logging, security
  db/                   engine + session
  models/               SQLAlchemy 2.0 ORM models
  schemas/              Pydantic DTOs
worker/                 Celery app (populated in Phase G)
alembic/                DB migrations
frontend/               Static site (populated in Phase I)
tests/                  pytest
docker-compose.yml      Postgres, Redis, Ollama, API, worker, beat
Dockerfile              API + worker image
pyproject.toml          Python project + deps
```

## Architectural invariants

- **Agents NEVER write to the DB.** The **Reflection Engine** is the *only*
  write gate. All other agents emit events; writes are applied only after a
  checkpoint is confirmed.
- **LLM output is JSON only.** Non-JSON responses are retried; repeated
  failures are routed to `dead_letter`.
- **Every major decision requires human approval.** The UI surfaces a
  checkpoint modal with Confirm / Revise / Reject.

# ADR 0001: Technology stack

- Status: Accepted
- Decision: DEC-001
- Date: 2026-12-21
- Decided by: the developer, when SDLC-122 was planned
- Work item: SDLC-122 (Project setup: repository, CI/CD, environments and application skeleton)

## Context

The Employee Leave Management System is a greenfield web application. The Business Requirements
Document describes what the system must do but names no technology stack. SDLC-122 must put a
stack, a database with migrations, a CI pipeline and a deployable dev environment in place so
that every later story is built, tested and released the same way. The non-functional
requirements ask for maintainability (NFR-05), a CI pipeline under 15 minutes, dependency and
secret scanning on every pull request, and WCAG 2.1 AA colour contrast in the design system.

## Decision

| Concern | Choice |
|---|---|
| Backend | Python 3.12, FastAPI, Pydantic settings |
| Persistence | PostgreSQL 16, SQLAlchemy 2, Alembic migrations |
| Frontend | React 18, TypeScript, Vite; Vitest and Testing Library |
| CI | GitHub Actions: lint, type check, tests with an 80% coverage gate, pip-audit / npm audit, gitleaks |
| Environments | Docker Compose for local development and for the dev host; images in GitHub Container Registry, tagged with the commit SHA |

Module layout:

```text
backend/    FastAPI app (app/api, app/core, app/db), alembic/ migrations, tests/
frontend/   Vite React TypeScript app
docs/adr/   architecture decision records
.github/    CI and deployment workflows
```

The backend applies pending migrations (`alembic upgrade head`) in its container entrypoint, so
every environment migrates the same way before serving traffic.

## Consequences

- One language per tier, each with mature typing: `mypy --strict` for the backend, TypeScript
  strict mode for the frontend.
- FastAPI generates an OpenAPI description, which later stories can use as the contract between
  frontend and backend.
- Alembic migrations are the only way the schema changes; every model change needs a migration.
- Docker is the one prerequisite for running everything locally; running the tiers without Docker
  needs Python 3.12, Node 20 and PostgreSQL 16.
- The dev environment is a single host running Docker Compose. It is not a production design;
  production hardening for the availability target (NFR-03) is out of scope for SDLC-122.

## Alternatives considered

- **NestJS + React.** One language (TypeScript) across both tiers. Rejected in favour of FastAPI
  for its smaller amount of framework boilerplate for a CRUD-and-workflow API and the developer's
  preference.
- **Spring Boot + React.** A mature enterprise stack with strong transaction support. Rejected as
  heavier to build, start and test than this application needs, which works against the
  15-minute CI target.

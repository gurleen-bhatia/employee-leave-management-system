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
| Backend | Python, FastAPI, Pydantic settings. The image runs Python 3.12; the code stays compatible with Python 3.11, which the SDLC platform verifier uses |
| Persistence | PostgreSQL 16, SQLAlchemy 2, Alembic migrations |
| Frontend | React 18, TypeScript, Vite; Vitest and Testing Library |
| CI | GitHub Actions: lint, type check, tests with an 80% coverage gate, pip-audit / npm audit, gitleaks |
| Environments | Docker Compose for local development and for the dev host; images in GitHub Container Registry, tagged with the commit SHA |

Backend dependencies are pinned in `requirements.txt` (runtime) and `requirements-dev.txt`
(tests and tooling); the image, CI and the verifier all install from these files. The backend is
run from source and is not built as a package.

The backend applies pending migrations (`alembic upgrade head`) in its container entrypoint, so
every environment migrates the same way before serving traffic.

## Repository layout

```text
pyproject.toml, requirements*.txt, alembic.ini, Dockerfile   the Python backend project, at the root
app/          FastAPI application (api/, core/, db/)
migrations/   Alembic migrations
tests/        backend tests
scripts/      container entrypoint
frontend/     Vite React TypeScript app, with its own package.json and Dockerfile
docs/adr/     architecture decision records
.github/      CI and deployment workflows
```

The Python project sits at the repository root, not in a `backend/` folder, because the SDLC
platform's verifier chooses a single stack profile from the files at the root. With the Python
project at the root it verifies the backend: lint, types, tests and coverage. The frontend lives
in `frontend/` and is verified by GitHub CI only.

The Alembic folder is named `migrations/`, not `alembic/`, so that it never shadows the
installed `alembic` package when tools run from the root.

## Consequences

- One language per tier, each with mature typing: `mypy --strict` for the backend, TypeScript
  strict mode for the frontend.
- FastAPI generates an OpenAPI description, which later stories can use as the contract between
  frontend and backend.
- Alembic migrations are the only way the schema changes; every model change needs a migration.
- Docker is the one prerequisite for running everything locally; running the tiers without Docker
  needs Python 3.11 or later, Node 20 and PostgreSQL 16.
- The backend and frontend are verified differently: the backend by both the platform verifier
  and GitHub CI, the frontend by GitHub CI alone.
- The dev environment is a single host running Docker Compose. It is not a production design;
  production hardening for the availability target (NFR-03) is out of scope for SDLC-122.

## Alternatives considered

- **NestJS + React.** One language (TypeScript) across both tiers. Not chosen: the developer
  selected FastAPI + React.
- **Spring Boot + React.** A mature enterprise stack with strong transaction support. Not chosen:
  the developer selected FastAPI + React; it is also heavier to build, start and test, which works
  against the 15-minute CI target.

# Employee Leave Management System

A web application for requesting, approving and tracking employee leave.

- Platform project id: `employee-leave-management-system` (see `PROJECT.yaml`)
- Requirements: Jira project `SDLC` on techment.atlassian.net is the source of truth.
- Technology stack: [ADR 0001](docs/adr/0001-technology-stack.md) (FastAPI + PostgreSQL 16,
  React + TypeScript + Vite, GitHub Actions, Docker Compose).

## Repository layout

| Path | What |
|---|---|
| `pyproject.toml` | Backend tool configuration (ruff, mypy, pytest, coverage) |
| `requirements.txt`, `requirements-dev.txt` | Pinned backend dependencies: runtime, then tests and tooling |
| `alembic.ini`, `Dockerfile` | Migration configuration and the backend image |
| `app/` | FastAPI application |
| `migrations/` | Alembic migrations |
| `tests/` | Backend tests |
| `frontend/` | React + TypeScript + Vite app |
| `docs/adr/` | Architecture decision records |

The Python project sits at the root because the SDLC platform's verifier uses a single stack
profile chosen from root-level files. The frontend is verified by GitHub CI only.

## Prerequisites

Either:

- Docker with Docker Compose v2 (recommended), or
- Python 3.11 or later (the image uses 3.12), Node 20 and PostgreSQL 16, to run each part
  without Docker.

## Start

```bash
docker compose up --build
```

This starts PostgreSQL, applies the database migrations, then starts the backend and the frontend.

| What | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Health endpoint | http://localhost:8000/api/health |
| API docs (OpenAPI) | http://localhost:8000/docs |

The health endpoint returns `200 {"status":"ok","database":"up"}`, or
`503 {"status":"degraded","database":"down"}` when the database cannot be reached.

Defaults come from `.env.example`. To override them, copy it to `.env`. Never commit `.env`;
CI fails if one is tracked.

## Run without Docker

Backend, from the repository root:

```bash
python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
export DATABASE_URL=postgresql+psycopg://leave:leave@localhost:5432/leave
alembic upgrade head
uvicorn --factory app.main:create_app --reload --port 8000
```

Frontend: see `frontend/README.md`.

## Tests

Backend, from the repository root. The tests use temporary SQLite databases, so no database
server is needed; set `TEST_POSTGRES_URL` to an empty PostgreSQL database to also run the
migration test against PostgreSQL, as CI does.

```bash
ruff check . && ruff format --check .
mypy
coverage run -m pytest
coverage report   # fails if coverage of app/ is under 80%
```

Frontend:

```bash
cd frontend
npm ci
npm run lint && npm run typecheck
npm run test:coverage   # fails if coverage is under 80%
```

## Database migrations

Migrations live in `migrations/versions/`. The backend container runs `alembic upgrade head`
before it starts, so `docker compose up` always migrates first.

```bash
alembic upgrade head                              # apply pending migrations
alembic revision --autogenerate -m "describe it"  # new migration from model changes
alembic downgrade -1                              # undo the last migration
```

## Dependencies

Backend dependencies are pinned in `requirements.txt` and `requirements-dev.txt`. When you add or
upgrade one, change the pin there and the matching entry in `pyproject.toml`.

## CI and deployment

`.github/workflows/ci.yml` runs on every pull request and on pushes to `main`:

| Job | Checks |
|---|---|
| `backend` | ruff lint and format, mypy --strict, `coverage run -m pytest` and `coverage report` (80% gate, including the migration test on PostgreSQL 16), pip-audit |
| `frontend` | ESLint, TypeScript type check, Vitest with an 80% coverage gate, npm audit (high and above) |
| `secrets` | gitleaks over the full history; the failure names the offending file |
| `env-files` | fails, naming the file, if any `.env` or `.env.*` other than `.env.example` is tracked |

`.github/workflows/deploy-dev.yml` runs after CI passes on `main`: it builds the backend and
frontend images, pushes them to GitHub Container Registry tagged with the commit SHA, and deploys
them to the dev host with `docker compose pull && docker compose up -d`. The backend applies
pending migrations on start and the job prints the migration log.

## Known gaps

- **Dev host not configured (AC-3).** The repository secrets `DEV_HOST`, `DEV_USER` and
  `DEV_SSH_KEY` (in the `dev` environment) are not set yet, and no dev host is provisioned. Until
  they are, the deploy job pushes images and then skips deployment with a notice. The dev host
  needs Docker Compose and a `~/leave-management/.env` with its own `POSTGRES_*` credentials.
  Set the repository variable `DEV_API_BASE_URL` to the dev backend's public URL.
- **Merge blocking needs branch protection (AC-2).** CI fails on a failing test or low coverage,
  but a failed check blocks merging only when `main` is protected with the `backend`, `frontend`,
  `secrets` and `env-files` checks marked as required. That is a GitHub repository setting.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

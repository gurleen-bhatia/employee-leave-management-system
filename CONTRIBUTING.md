# Contributing

## Branches

- `main` is always releasable and deploys to dev. Never commit to it directly.
- Work on a short-lived branch named after the Jira item: `feature/SDLC-123-short-name`,
  `fix/SDLC-123-short-name`.
- Open a pull request into `main`. It can merge once every CI check is green.

## Repository layout

The Python backend project is at the repository root (`pyproject.toml`, `requirements*.txt`,
`app/`, `migrations/`, `tests/`) because the SDLC platform's verifier uses a single stack profile
chosen from root-level files. The frontend is in `frontend/` and is verified by GitHub CI only.
Run backend commands from the root and frontend commands from `frontend/`.

Backend code must run on Python 3.11 (the verifier's interpreter) as well as 3.12 (the image):
do not use 3.12-only syntax such as `type` statements or class-level generic parameters.

## Commit messages

Use [Conventional Commits](https://www.conventionalcommits.org/) with the Jira key as the scope:

```text
feat(SDLC-123): add leave request form
fix(SDLC-123): reject end dates before start dates
test(SDLC-123): cover overlapping requests
docs: explain the migration workflow
```

Types: `feat`, `fix`, `test`, `docs`, `refactor`, `ci`, `build`, `chore`.

## Checks every pull request must pass

| Check | Run locally |
|---|---|
| Install backend dependencies | `pip install -r requirements.txt -r requirements-dev.txt` |
| Backend lint and format | `ruff check . && ruff format --check .` |
| Backend types | `mypy` |
| Backend tests, 80% coverage | `coverage run -m pytest && coverage report` |
| Backend dependency audit | `pip install pip-audit && pip-audit -r requirements.txt` |
| Frontend lint, types | `cd frontend && npm run lint && npm run typecheck` |
| Frontend tests, 80% coverage | `cd frontend && npm run test:coverage` |
| Frontend dependency audit | `cd frontend && npm audit --audit-level=high` |
| Secret scan | gitleaks, in CI |
| No `.env` files | in CI |

## Rules

- Every behaviour change comes with tests.
- Every schema change comes with an Alembic migration in `migrations/versions/`.
- Every new backend dependency is pinned in `requirements.txt` or `requirements-dev.txt` and
  mirrored in `pyproject.toml`.
- Never commit secrets or a `.env` file. Put new settings in `.env.example` with placeholder
  values, and real values in the CI or hosting secret store.
- Record significant technical decisions as an ADR in `docs/adr/`.

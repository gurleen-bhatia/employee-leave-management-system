# Contributing

## Branches

- `main` is always releasable and deploys to dev. Never commit to it directly.
- Work on a short-lived branch named after the Jira item: `feature/SDLC-123-short-name`,
  `fix/SDLC-123-short-name`.
- Open a pull request into `main`. It can merge once every CI check is green.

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
| Backend lint and format | `cd backend && ruff check . && ruff format --check .` |
| Backend types | `cd backend && mypy` |
| Backend tests, 80% coverage | `cd backend && pytest` |
| Backend dependency audit | `cd backend && pip-audit` |
| Frontend lint, types | `cd frontend && npm run lint && npm run typecheck` |
| Frontend tests, 80% coverage | `cd frontend && npm run test:coverage` |
| Frontend dependency audit | `cd frontend && npm audit --audit-level=high` |
| Secret scan | gitleaks, in CI |
| No `.env` files | in CI |

## Rules

- Every behaviour change comes with tests.
- Every schema change comes with an Alembic migration.
- Never commit secrets or a `.env` file. Put new settings in `.env.example` with placeholder
  values, and real values in the CI or hosting secret store.
- Record significant technical decisions as an ADR in `docs/adr/`.

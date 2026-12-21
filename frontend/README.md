# Frontend

React 18 + TypeScript (strict) + Vite. Tests use Vitest and Testing Library. See
[ADR 0001](../docs/adr/0001-technology-stack.md).

## Run

With Docker, from the repository root: `docker compose up --build`, then open
http://localhost:5173.

Without Docker (Node 20.19 or later), with the backend on http://localhost:8000:

```bash
cd frontend
npm install          # npm ci once package-lock.json is committed
npm run dev          # http://localhost:5173; /api is proxied to http://localhost:8000
```

`VITE_API_BASE_URL` sets the backend origin and is read at build time. When it is unset, the app
calls `/api/...` on its own origin, which the dev server proxies to the backend.

## Checks

```bash
npm run lint            # ESLint, including jsx-a11y; warnings fail
npm run typecheck       # tsc --noEmit
npm run test            # Vitest
npm run test:coverage   # fails if lines, functions, branches or statements are under 80%
npm run build
```

## Layout

| Path | What |
|---|---|
| `src/styles/tokens.css` | Design tokens: colours (with their WCAG contrast ratios), typography, spacing, breakpoints, focus ring |
| `src/styles/global.css` | Base styles, focus styles, app shell and responsive layout |
| `src/components/AppShell.tsx` | Skip link, banner, main navigation, main region, footer |
| `src/pages/HealthPage.tsx` | Shows `GET /api/health`: up (200), database down (503) or unreachable |
| `src/api/health.ts` | The health API client |

## Design system rules

- Use the tokens in `tokens.css`; do not write literal colours in components.
- Text and its background must meet 4.5:1; focus rings and control borders 3:1. Record the ratio
  next to any new colour token.
- Every interactive element has an accessible name and keeps the `:focus-visible` ring.
- Status is never shown by colour alone; it always has a text label.
- Interactive targets are at least `--target-min-size` (44px) high.

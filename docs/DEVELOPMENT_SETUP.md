# Local Development Setup

> **Superseded by [`LOCAL_DEVELOPMENT.md`](../LOCAL_DEVELOPMENT.md)** (quick start: `pwsh -File scripts\start-local.ps1`). Kept for history.

## Prerequisites

| Tool | Version | Notes |
|---|---|---|
| Python | 3.12.x | `py -3.12` on Windows |
| Node.js | 22 LTS | |
| npm | **11+** | npm 10 crashes resolving this dependency tree. Use `npx npm@11 …` or install npm 11 |
| PostgreSQL | 17 | Native Windows install (see ADR-012). pgAdmin 4 is bundled |
| Git, GitHub CLI | latest | |

Docker is optional for now (ADR-012). Compose files are added once Docker is available.

## 1. Database (one time)

Run in **your own terminal**. It prompts for the PostgreSQL superuser password, which is never stored:

```powershell
pwsh -File scripts/setup-local-db.ps1      # defaults: E:\PostgreSql\bin, localhost:5432
```

This creates:

| Object | Purpose |
|---|---|
| `lumora_owner` role | Owns the schema; used only for Alembic migrations |
| `lumora_app` role | Runtime role: `SELECT/INSERT/UPDATE/DELETE` only, no DDL, 15 s statement timeout |
| `lumora_dev` database | Development |
| `lumora_test` database | Automated tests (wiped by the suite) |
| `backend/.env` | Generated credentials (git-ignored) |

PostgreSQL accepts connections only from `127.0.0.1` / `::1` (`pg_hba.conf`), so nothing is exposed to the network.

**pgAdmin:** open *pgAdmin 4* from the Start menu (installed with PostgreSQL at `E:\PostgreSql\pgAdmin 4`). Register a server at `localhost:5432` and connect as `lumora_owner` to browse `lumora_dev`.

## 2. Backend

```powershell
cd backend
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements\dev.txt
.venv\Scripts\alembic upgrade head                 # owner role from MIGRATIONS_DATABASE_URL in backend/.env
.venv\Scripts\python -m app.cli.db_check            # read-only diagnostics; never prints credentials
.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/api/v1/docs (disabled in production).

Checks:

```powershell
.venv\Scripts\python -m ruff format --check .
.venv\Scripts\python -m ruff check .
.venv\Scripts\python -m mypy app
.venv\Scripts\python -m pytest                      # DB tests use TEST_DATABASE_URL from backend/.env
```

## Pre-commit hooks (one time)

```powershell
backend\.venv\Scripts\pre-commit install
```

On every commit this runs: private-key detection, large-file guard (>500 KB), merge-conflict markers, YAML/JSON validity, EOF/line-ending checks, Ruff lint + format (backend) and the forbidden-files check. Run on everything with `backend\.venv\Scripts\pre-commit run --all-files`. CI remains authoritative (gitleaks full-history scan runs there).

## 3. Frontend

```powershell
cd frontend
npx npm@11 ci
npm run dev                                         # http://localhost:5173, proxies /api → :8000
```

Checks: `npm run format:check`, `npm run lint`, `npm run typecheck`, `npm test`, `npm run build`, `npx playwright test` (first time: `npx playwright install chromium`).

## Troubleshooting

| Symptom | Fix |
|---|---|
| `Cannot read properties of null (reading 'edgesOut')` from npm | You are on npm 10. Use `npx npm@11 install` |
| Home page shows "API unavailable: Database is not reachable." | Run step 1, then restart the backend |
| `password authentication failed for user "lumora_app"` | Re-run `scripts/setup-local-db.ps1` (it rotates passwords and rewrites `backend/.env`) |

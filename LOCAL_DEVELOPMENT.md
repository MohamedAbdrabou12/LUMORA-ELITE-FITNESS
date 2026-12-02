# Local Development

_Verified 2026-12-02: `scripts/start-local.ps1` started both services and the full chain website → API → PostgreSQL responded._

## Quick start (Windows)
```powershell
cd E:\Lumora
pwsh -File scripts\start-local.ps1     # checks, migrations, starts API + website
# open http://localhost:5173
pwsh -File scripts\stop-local.ps1      # stops only what start-local started
```

| URL | What |
|---|---|
| **http://localhost:5173** | Website (dev server; `/api` is proxied to the backend) |
| http://127.0.0.1:8000/api/v1 | API |
| http://127.0.0.1:8000/api/v1/docs | Interactive API docs (disabled in production) |
| http://localhost:5173/styleguide | Design-system gallery (noindex) |

Logs: `logs\backend.log`, `logs\frontend.log`. PIDs: `.run\` (both git-ignored).

## Requirements (installed and verified on this machine)
| Software | Version | Notes |
|---|---|---|
| PostgreSQL | 17.4 | Windows service `postgresql-x64-17` (must be Running) |
| Python | 3.12 | backend venv at `backend\.venv` |
| Node.js | 22 | |
| npm | **11** | npm 10 crashes on this dependency tree. Use `npx npm@11 …` |
| PowerShell | 7+ (`pwsh`) | for the scripts |
| Git, GitHub CLI | latest | |
| FFmpeg | 9.1 (winget `Gyan.FFmpeg`) | media/video scripts only |

## First-time setup (already done on this machine)
```powershell
pwsh -File scripts\setup-local-db.ps1 -AdminUser postgres   # roles, schema, test DB, backend\.env
cd backend; py -3.12 -m venv .venv; .venv\Scripts\python -m pip install -r requirements\dev.txt
.venv\Scripts\pre-commit install
cd ..\frontend; npx npm@11 ci; npx playwright install chromium
```

## Environment variables (names only; values live in `backend\.env`, never in Git)
`APP_ENV`, `SECRET_KEY`, `CORS_ALLOWED_ORIGINS`, `DATABASE_URL`, `MIGRATIONS_DATABASE_URL`, `TEST_DATABASE_URL`, `TEST_MIGRATIONS_DATABASE_URL`, and optionally `EMAIL_BACKEND` (`console` default: OTP codes print to the backend console/log), `EMAIL_FROM`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_USE_TLS`. Frontend (optional): `VITE_API_BASE_URL`, `VITE_MEDIA_BASE_URL`. Template: `.env.example`.

## Running things individually
```powershell
# Backend
cd backend
.venv\Scripts\python -m app.cli.db_check          # read-only DB diagnostics
.venv\Scripts\alembic upgrade head                # owner role from .env
.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
# Frontend
cd frontend
npm run dev                                       # http://localhost:5173
```

## Tests
```powershell
cd backend
.venv\Scripts\python -m ruff format --check . ; .venv\Scripts\python -m ruff check .
.venv\Scripts\python -m mypy app
.venv\Scripts\python -m pytest -q                 # uses lumora_test (TEST_* in .env)
cd ..\frontend
npm run format:check; npm run lint; npm run typecheck; npm test; npm run build
npx playwright test                               # serves build/ like production hosting
```

## Local media (git-ignored)
Client photos and video for the site live in `frontend\public\media\transformations` and `frontend\public\media\video`. They're generated from `reference\` by `scripts\media\*.py` (see `MEDIA_ASSETS_CATALOG.md`). Without them the site still works: images show empty frames and the hero falls back to the gradient.

## Signing in locally
OTP codes are sent with the **console** email backend in development: the code appears in `logs\backend.out.log` (or the uvicorn console). Admin/trainer roles are granted in the database (staff management UI is pending, task `FE-08`).

## Troubleshooting
| Symptom | Fix |
|---|---|
| `Port 5173/8000 is already in use` | `pwsh -File scripts\stop-local.ps1`, or close the other process |
| `PostgreSQL service … is Stopped` | Start it in the Services app, or `Start-Service postgresql-x64-17` (admin) |
| Programs page shows "Try again" | API not running or the DB is unreachable. Check `logs\backend.log` and `db_check` |
| `password authentication failed` | Re-run `scripts\setup-local-db.ps1 -AdminUser postgres` (rotates app credentials) |
| npm `Cannot read properties of null (reading 'edgesOut')` | You're on npm 10. Use `npx npm@11 install` |
| Hydration error on `/about` in a custom server | The host must serve `/about/index.html` for `/about` (see `frontend/tests/e2e/serve.mjs`) |

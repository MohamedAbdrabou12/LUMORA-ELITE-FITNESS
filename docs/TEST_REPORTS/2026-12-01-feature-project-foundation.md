# Test Report — feature/project-foundation

**Date:** 2026-12-01 · **Environment:** Windows 10, Python 3.12.0, Node 22.16.0, npm 11.21.3 (via npx), Chromium (Playwright 1.65.1)

Every result below was produced by an actual local run.

## Backend (`backend/`)

| Check | Command | Result |
|---|---|---|
| Format | `ruff format --check .` | ✅ 21 files formatted |
| Lint | `ruff check .` | ✅ All checks passed |
| Types | `mypy app` (strict) | ✅ No issues in 20 source files |
| Tests | `pytest` | ✅ **12 passed, 1 skipped** |

Skipped: `test_ready_returns_ok_with_database` needs `TEST_DATABASE_URL`. The local test database can't be created until the owner runs `scripts/setup-local-db.ps1` (OQ-32). The test runs in CI against the PostgreSQL service.

Coverage: liveness envelope, security headers, request-ID echo and sanitisation, 404 error envelope, 503 readiness without a DB, CORS allow/deny, production-config guards (placeholder secret, short secret, valid config), CORS parsing, log redaction of secrets, emails and phones.

## Frontend (`frontend/`)

| Check | Command | Result |
|---|---|---|
| Format | `npm run format:check` | ✅ |
| Lint | `npm run lint` (max-warnings 0) | ✅ (after fixing 1 unused-arg error) |
| Types | `npm run typecheck` | ✅ |
| Unit/component | `npm test` (Vitest 4.1.12) | ✅ **6 passed** (2 files) |
| Build | `npm run build` | ✅ `/` pre-rendered to `build/client/index.html` + SPA fallback |
| E2E | `npx playwright test` | ✅ **9 passed** (3 tests × desktop, tablet, mobile) |
| Audit | `npm audit` | ✅ 0 vulnerabilities |

E2E covers: title and heading render, no console/page errors, content present with JavaScript disabled (pre-rendering), no horizontal overflow.

## Integration (manual, real processes)

| Step | Result |
|---|---|
| `uvicorn app.main:app` + `react-router dev` started | ✅ |
| `GET :8000/api/v1/health/live` | ✅ 200, envelope, `X-Request-ID`, CSP header |
| `GET :5173/api/v1/health/ready` (through the Vite proxy) | ✅ 503 `SERVICE_UNAVAILABLE` (expected: DB credentials not yet created) |
| Chromium screenshot of `/` | ✅ Page renders; status shows "API unavailable: Database is not reachable." |

## Issues found and fixed
1. `check-forbidden-files.sh` gave false passes under a non-UTF-8 locale (fixed earlier in bootstrap).
2. Vitest 3.2.7 had critical advisories → upgraded to 4.1.12.
3. npm 10 arborist crash (`edgesOut`) → npm 11 required (ADR-011).
4. `react-router typegen` silently tried to install `isbot` with npm 10, corrupting `node_modules` → `isbot` declared explicitly.
5. Ruff treated `alembic` as first-party (local folder name) → isort config.

## Not yet run
- Database integration and migration tests (blocked: OQ-32).
- CI on GitHub (blocked: GitHub authentication).

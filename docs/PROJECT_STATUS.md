# Project Status

_Last updated: 2026-12-01 (verified against GitHub and CI, not from memory)_

| Phase | Status |
|---|---|
| 0 — Repository & discovery | ✅ Merged (#49) |
| 1 — Foundation | ✅ Merged (#51, #60, #66). Docker Compose deferred (ADR-012) |
| 2 — Core backend | ✅ Merged: packages (#68), email (#70), lead capture (#71), OTP auth (#74), customer API (#75), admin leads + RBAC (#76), receipt email (#78). API docs polish (#15) open |
| 3 — Design system | ⛔ Blocked on the visual reference image (OQ-31) |
| 4 — Public website | 🔵 Design-independent API layer merged (#80); pages blocked on OQ-31 |
| 6 — Admin system | 🔵 CSV export backend merged (#81); UI blocked on OQ-31 |
| 5, 7–9 | ⚪ Not started |

## Verified working
- **API (`/api/v1`)**: health; packages (brochure-seeded, unverified claims hidden); booking requests (validation, dedup, consent ledger, rate limits, audit, receipt email); passwordless email OTP with revocable sessions, CSRF and Origin checks; `/me` (own data only); admin leads with trainer-scoped RBAC, notes, assignment, audited CSV export.
- **Frontend**: React Router 7 foundation, typed API clients, CSRF handling, booking validation mirroring the backend, attribution capture.
- **Database**: 17 tables, migrations `0001`/`0002`, brochure prices protected by a DB check, consent-gated media/testimonials, least-privilege runtime role. CI runs the migration round-trip, a model↔migration drift check, and integrity tests against PostgreSQL 17.
- **CI on `main`**: repository hygiene (gitleaks, forbidden files), backend (Ruff, mypy strict, pytest with PostgreSQL, pip-audit), frontend (format, ESLint, tsc, Vitest, build, Playwright on 3 viewports, npm audit).
- **Repository**: `main` protected (PR + required checks + linear history), Dependabot alerts/updates, secret scanning and push protection.

## Blockers needing the owner
| Blocker | Impact | Owner action |
|---|---|---|
| Local DB setup not run yet (`backend/.env` absent) | Local verification against `Lumora_DB` and pgAdmin pending (CI covers PostgreSQL) | Run `pwsh -File scripts\setup-local-db.ps1` (as `postgres` if `mohamed` lacks CREATE on `Lumora_DB`) |
| Visual reference image inaccessible (OQ-31) | Phase 3 design system and all public pages | Upload the image file |
| Transformation photo provenance (OQ-01/02) | No real client stories | Confirm per image |
| ESLint 10 blocked by `eslint-plugin-jsx-a11y` | Stay on ESLint 9 (accessibility lint kept) | None |

## Dependency decisions
Closed without merging, with reasons on each PR: #56 (React Router 8 node package alone), #62 (`@eslint/js` 10 with ESLint 9), #63 (Node 26 types on a Node 22 runtime), #69 (ESLint 10; jsx-a11y unsupported).

## Progress log
| Date | Entry |
|---|---|
| 2026-12-01 | Environment inspected; GitHub CLI installed; repo initialized; Phase 0 docs written. |
| 2026-12-01 | GitHub authenticated as MohamedAbdrabou12; repo `LUMORA-ELITE-FITNESS` connected; protections enabled; 47 backlog issues created. |
| 2026-12-01 | Owner merged #49/#51. 10 Dependabot PRs merged after full CI; 4 closed as incompatible. |
| 2026-12-01 | #60 hooks/EditorConfig, #66 database, #68 packages API, #70 email merged (all CI green). Issues #2–#5, #7–#9 closed with evidence. |
| 2026-12-01 | Lead capture #71 merged after CI caught two SQLAlchemy 2.1 deprecations and a test-order dependency (all fixed). Issue #12 closed. |
| 2026-12-01 | Process: changelog moved to per-PR fragments (`docs/changes/`) to end recurring CHANGELOG conflicts. |
| 2026-12-01 | #74 auth, #75 customer API, #76 admin + RBAC, #78 receipt email, #80 frontend API layer, #81 CSV export merged (all CI green). Issues #10, #11, #13, #14, #77, #79 closed. |

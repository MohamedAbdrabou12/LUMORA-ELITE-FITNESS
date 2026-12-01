# Changelog

All notable changes to this project are documented here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow SemVer once releases begin.

## [Unreleased]

> From 2026-12-01, new entries are added as fragments in [`docs/changes/`](changes/README.md) and folded in here at release time.

### Added
- Lead capture (#12): `POST /api/v1/bookings` with strict validation (E.164 phones, emirate rules), honeypot + minimum fill time, per-IP/per-email rate limits (429 + Retry-After), lead de-duplication by email or phone with an advisory lock, idempotency key and 10-minute duplicate suppression, per-channel opt-in consent ledger, first/last-touch attribution, audit log entries, and status rules from ADR-016.
- Transactional email (#9): provider-agnostic backend (console for dev, SMTP with STARTTLS, in-memory for tests), HTML-escaped OTP and request-received templates; staging/production refuse to start with the console backend or SMTP without TLS.
- Packages API (#8): `GET /api/v1/packages` and `/packages/{code}` from the seeded catalogue; prices as minor units + formatted AED; only public features (unverified claims hidden); cacheable for 5 minutes.
- `.editorconfig` and pre-commit hooks (private-key detection, large files, YAML/JSON, Ruff, forbidden files); Dependabot ignores piecemeal React Router major bumps (#2).
- Database foundation (#5): SQLAlchemy models for 17 tables, migration `0001_initial_schema`, seed migration `0002` (roles + packages verbatim from the brochure, with a DB check that total = sessions × per-session price), media approval workflow, lead lifecycle rules. Tests: migration round-trip + model/migration sync, integrity tests run as the least-privilege role. `setup-local-db.ps1` now inspects, backs up and reuses the existing `Lumora_DB` non-destructively.
- Phase 1 foundation: FastAPI backend (config, structured logging with redaction, error envelope, request-ID and security-header middleware, async SQLAlchemy session, Alembic async environment, health endpoints) and React Router 7 + Vite + Tailwind frontend (pre-rendered home, typed API client, API status). Tests: pytest, Vitest, Playwright. CI workflows for frontend and backend (with PostgreSQL 17 service and migration round-trip). Dependabot for npm and pip. `scripts/setup-local-db.ps1` for least-privilege local database roles. `docs/DEVELOPMENT_SETUP.md`.
- Repository foundation: README, CONTRIBUTING, SECURITY, CODE_REVIEW_GUIDELINES, PR and issue templates, Dependabot (GitHub Actions), repository-hygiene CI (gitleaks secret scan, forbidden-files check), `.gitignore` protecting private reference material, placeholder `.env.example`.
- Phase 0 documentation: project overview, requirements (official packages transcribed from the brochure), architecture, database design, API design, security and privacy plan, asset inventory, open questions, development roadmap, architecture decision records, status and feature tracking.

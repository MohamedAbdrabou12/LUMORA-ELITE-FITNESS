# Changelog

All notable changes to this project are documented here. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow SemVer once releases begin.

## [Unreleased]

### Added
- `.editorconfig` and pre-commit hooks (private-key detection, large files, YAML/JSON, Ruff, forbidden files); Dependabot ignores piecemeal React Router major bumps (#2).
- Phase 1 foundation: FastAPI backend (config, structured logging with redaction, error envelope, request-ID and security-header middleware, async SQLAlchemy session, Alembic async environment, health endpoints) and React Router 7 + Vite + Tailwind frontend (pre-rendered home, typed API client, API status). Tests: pytest, Vitest, Playwright. CI workflows for frontend and backend (with PostgreSQL 17 service and migration round-trip). Dependabot for npm and pip. `scripts/setup-local-db.ps1` for least-privilege local database roles. `docs/DEVELOPMENT_SETUP.md`.
- Repository foundation: README, CONTRIBUTING, SECURITY, CODE_REVIEW_GUIDELINES, PR and issue templates, Dependabot (GitHub Actions), repository-hygiene CI (gitleaks secret scan, forbidden-files check), `.gitignore` protecting private reference material, placeholder `.env.example`.
- Phase 0 documentation: project overview, requirements (official packages transcribed from the brochure), architecture, database design, API design, security and privacy plan, asset inventory, open questions, development roadmap, architecture decision records, status and feature tracking.

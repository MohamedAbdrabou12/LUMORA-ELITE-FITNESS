### Fixed
- Alembic now reads `MIGRATIONS_DATABASE_URL` from `backend/.env`. Previously it fell back to the runtime role, which cannot run DDL.
### Added
- `python -m app.cli.db_check`: read-only database diagnostics (role, schema, privileges, migration revision, seed data) that never print credentials. Local `Lumora_DB` migrated and verified (see `docs/TEST_REPORTS/2026-12-02-local-lumora-db.md`).

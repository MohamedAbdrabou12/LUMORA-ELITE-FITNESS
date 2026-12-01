# Test Report — local Lumora_DB integration

**Date:** 2026-12-02 · **Server:** PostgreSQL 17.4 (Windows), `localhost:5432` · **Setup:** `scripts/setup-local-db.ps1 -AdminUser postgres` (run by the owner; backup `backups/20261201-235818`)

All results below are from actual runs. Credentials were never printed.

## Pre-migration inspection (`backups/20261201-235818/inspection.txt`)
- `Lumora_DB` owned by `postgres`, UTF-8, only schema `public` with **no tables**, extension `plpgsql` only, so there was no existing data to preserve or conflict with.
- `mohamed` is not a superuser (hence `-AdminUser postgres`).

## Connection checks (`python -m app.cli.db_check`)
| | Runtime `lumora_app` | Migrations `lumora_owner` |
|---|---|---|
| Database / schema | `Lumora_DB` / `lumora` | `Lumora_DB` / `lumora` |
| `search_path` | `lumora, public` | `lumora, public` |
| Superuser | **No** | No |
| Can CREATE in schema | **No** (least privilege) | Yes |

## Migration
- Bug found first: `alembic/env.py` ignored `MIGRATIONS_DATABASE_URL` in `backend/.env` and would have fallen back to the DML-only runtime role. Fixed (setting + env.py).
- Offline preview (`alembic upgrade head --sql`): 18 CREATE TABLE, 24 CREATE INDEX, 1 CREATE TYPE, 38 INSERT, 1 UPDATE (alembic_version only). **0 DROP/TRUNCATE/DELETE.**
- Applied as `lumora_owner`. Verified as `lumora_app`: **17 tables, revision `0002_seed_roles_and_packages`, roles `customer,trainer,admin`.**

## Package data in Lumora_DB (read as `lumora_app`)
| Package | Sessions | Days | Total AED | Per session | Popular | Features (public) |
|---|---|---|---|---|---|---|
| Silver Starter | 12 | 60 | 2028 | 169 | no | 8 (7) |
| Gold Transform | 24 | 120 | 3600 | 150 | yes | 11 (10) |
| Platinum Signature | 24 | 180 | 4320 | 180 | no | 12 (12) |

Matches the brochure exactly. The hidden feature is "Certified Personal Trainer" (pending verification, OQ-03).

## Full backend suite against local `lumora_test`
```
pytest: 151 passed, 1 skipped in 11.67s
```
The skip is `test_ready_returns_503_when_database_unreachable` (only meaningful without a database). This is the **first local run of every DB test**: migration round-trip + drift check, integrity, bookings, OTP auth, customer isolation, admin RBAC, CSV export.

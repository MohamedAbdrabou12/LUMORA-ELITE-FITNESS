# Database Status

_Verified 2026-12-02 by direct queries. No credentials are recorded here._

## Server & connection
| Item | Value |
|---|---|
| Engine | **PostgreSQL 17.4** (Windows service `postgresql-x64-17`, `E:\PostgreSql`) |
| Host / port | `localhost:5432` (pgAdmin label "Mohamed_PostgreSql 17" → same server) |
| Network exposure | `pg_hba.conf` allows only `127.0.0.1` / `::1` |
| Main database | **`Lumora_DB`** (owner `postgres`, UTF-8) → app schema **`lumora`** |
| Test database | **`lumora_test`** (owner `lumora_owner`), schema `lumora` |
| Backend config | `backend/.env` (git-ignored): `DATABASE_URL` → `lumora_app@…/Lumora_DB`; `MIGRATIONS_DATABASE_URL` → `lumora_owner@…/Lumora_DB`; `TEST_*` → `lumora_test` |
| Connection check | `python -m app.cli.db_check` → **both roles connect**; API `/api/v1/health/ready` → `database: ok` |

## Roles & privileges (no passwords)
| Role | Purpose | Superuser | CREATE in `lumora` | Table privileges |
|---|---|---|---|---|
| `lumora_owner` | Owns schema; **Alembic only** | No | Yes | Owner |
| `lumora_app` | **Runtime** (FastAPI) | No | **No** | `SELECT, INSERT, UPDATE, DELETE` only (no TRUNCATE/REFERENCES/TRIGGER) |

`search_path` for both: `lumora, public`. `lumora_app` has `statement_timeout = 15s`. A test (`test_app_role_cannot_change_schema`) proves the runtime role cannot CREATE or DROP tables.

## Schema (`lumora`), revision `0003_contact_messages`
**18 application tables** + `alembic_version`: users, roles, user_roles, user_sessions, otp_codes, packages, package_features, trainers, leads, bookings, marketing_consents, admin_notes, media_assets, testimonials, chat_conversations, chat_messages, activity_logs, contact_messages.

| Object | Count |
|---|---|
| Primary keys | 18 |
| Foreign keys | 22 |
| Unique constraints | 9 |
| Check constraints | 25 (incl. `total = sessions × per-session price`, consent-gated customer media/testimonials, emirate/goal/status lists) |
| Indexes | 51 |
| Enum | `lead_status`: NEW, CONTACTED, INTERESTED, BOOKING_REQUESTED, CONVERTED, LOST |
| Extensions | `plpgsql 1.0`, `pg_trgm 1.6` |

### Relationships (ON DELETE: c=cascade, n=set null, r=restrict)
```
users ─┬─< user_roles >── roles (r)          users ─< user_sessions (c)
       ├─< leads.user_id (n)                 users ─< trainers.user_id (n)
       └─< admin_notes.author (n), activity_logs.actor (n), media_assets.approved_by (n)
leads ─┬─< bookings (c) ──> packages (r)
       ├─< marketing_consents (c)            leads ──> trainers (n), packages[converted] (r)
       ├─< admin_notes (c)                   chat_conversations ──> leads (n)
       └─ chat_conversations ─< chat_messages (c)
packages ─< package_features (c)             testimonials ──> media_assets ×2 (r), packages (n), trainers (n)
trainers ──> media_assets[photo] (n)
```
Restrict rules protect business data: a package referenced by a booking cannot be deleted, and a role in use cannot be deleted.

## Migration history
| Revision | Content | Lumora_DB | lumora_test |
|---|---|---|---|
| `0001_initial_schema` | All tables, constraints, indexes, enum | ✅ applied | ✅ (re-applied by every test run) |
| `0002_seed_roles_and_packages` | 3 roles, 3 packages, 31 features (verbatim brochure) | ✅ applied | ✅ |
| `0003_contact_messages` | New `contact_messages` table (FK → leads, cascade), 3 indexes, 2 checks. Additive only | ✅ applied 2026-12-02 (**head**) | ✅ |

Applied to `Lumora_DB` on 2026-12-02 as `lumora_owner`, after an offline SQL preview showing **0 DROP/TRUNCATE/DELETE** statements. `scripts/start-local.ps1` runs `alembic upgrade head` (no-op when current).

## Data in Lumora_DB (live counts)
3 packages · 31 package features (29 public; "Certified Personal Trainer" ×2 hidden, ADR-015) · 3 roles · **0 users, 0 leads, 0 bookings, 0 consents** (no customer data yet).

Package data (read as `lumora_app`): Silver 12/60/AED 2,028/169 · Gold 24/120/3,600/150 (most popular) · Platinum 24/180/4,320/180. Matches the brochure.

## Tests
- **Local (`lumora_test`):** `pytest` → **152 passed, 1 skipped** (the skip only applies without a DB). Covers the migration round-trip + model↔migration drift check, constraints, bookings, OTP, customer isolation, admin RBAC, analytics and CSV export.
- **CI:** same suite on a PostgreSQL 17 service container with the same owner/app role split.
- Test data uses `lumora-test-*@example.com` and is deleted after each session; `lumora_test` only.

## Backups
| Path | Content |
|---|---|
| `backups/20261201-235818/` | Pre-change `Lumora_DB.dump` (pg_dump custom), `Lumora_DB.schema.sql`, `inspection.txt` (taken before any change) |
| `backups/20261201-235552/` | Empty (from an earlier setup attempt that stopped before backing up) |
`backups/` is git-ignored.

## Outstanding database tasks
- Package/feature **admin management** API (prices editable through admin with audit). Task `BE-06`.
- Media assets/testimonials **management** API. Task `BE-07`.
- Admin view of contact messages (mark handled). Task `BE-10`.
- Retention jobs (purge OTP codes > 24 h, expired sessions > 30 d). Task `BE-09`.
- Production: managed PostgreSQL, automated backups, restore test (Phase 9).

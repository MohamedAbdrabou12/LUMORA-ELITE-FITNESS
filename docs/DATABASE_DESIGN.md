# Database Design

PostgreSQL 17. Status: **Implemented** in migrations `0001_initial_schema` and `0002_seed_roles_and_packages` (`backend/alembic/versions/`). Locally, tables live in the dedicated `lumora` schema inside the existing `Lumora_DB` (ADR-014). In CI they live in `public`.

## Changes from the Phase 0 design

| Change | Reason |
|---|---|
| **New `media_assets` table** with an approval workflow (`pending` → `approved`/`rejected`, approver and timestamp) and a DB check that **customer media cannot be approved without a consent reference** | Owner asked for an asset-approval system before launch |
| `testimonials.before_media_id` / `after_media_id` and `trainers.photo_asset_id` reference `media_assets` (instead of free-text URLs) | Published media must be an approved asset |
| **`package_features.is_public`**: brochure text is stored verbatim; *Certified Personal Trainer* is `false` until verified (OQ-03) | Do not publish unverified qualification claims (ADR-015) |
| `bookings.fitness_goal` / `training_location_type` constrained to fixed lists | Data quality for analytics |
| `leads.country` defaults to `AE` with an ISO-3166 check | |
| Trigram (`pg_trgm`) name-search index **deferred** | Needs extension privileges; plain indexed search is adequate at launch volume |


## Conventions

- Primary keys: `uuid` (v4, generated in the application) unless noted.
- Every table has `created_at timestamptz NOT NULL DEFAULT now()`. Mutable tables also have `updated_at timestamptz NOT NULL` (set by the ORM).
- Money is stored as **integer minor units (fils)** plus a currency code. AED 2,028 → `202800`. No floats.
- Enumerations: PostgreSQL native enums for stable sets (`lead_status`); otherwise `text` + `CHECK`.
- Emails stored lower-cased in `email_normalized` (with a unique index where needed); phones stored in E.164.
- Soft deletion is **not** used for personal data. Erasure requests hard-delete or anonymize (see SECURITY_PLAN §Retention).
- Every foreign key column is indexed.

## Entity-relationship diagram

```mermaid
erDiagram
    users ||--o{ user_roles : has
    roles ||--o{ user_roles : grants
    users ||--o{ user_sessions : owns
    users ||--o| trainers : "may be"
    users ||--o| leads : "may link"
    leads ||--o{ bookings : submits
    packages ||--o{ bookings : "preferred in"
    packages ||--o{ package_features : lists
    trainers ||--o{ leads : "assigned to"
    leads ||--o{ marketing_consents : records
    leads ||--o{ admin_notes : has
    users ||--o{ admin_notes : writes
    testimonials }o--o| trainers : "trained by"
    testimonials }o--o| packages : "on package"
    chat_conversations ||--o{ chat_messages : contains
    chat_conversations }o--o| leads : "may link"
    users ||--o{ activity_logs : "acts in"
```

`otp_codes` is keyed by email (sign-in can happen before a user row exists), so it has no FK.

## Tables

### `roles`
| Column | Type | Notes |
|---|---|---|
| id | smallint PK | |
| name | text UNIQUE | `customer`, `trainer`, `admin` |
| description | text | |

Seeded by migration.

### `users`
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | |
| full_name | text NOT NULL | ≤ 120 chars |
| email | text NOT NULL | as entered |
| email_normalized | text NOT NULL UNIQUE | lower-case, trimmed |
| phone_e164 | text | |
| email_verified_at | timestamptz | set on first OTP success |
| is_active | boolean NOT NULL default true | |
| last_login_at | timestamptz | |
| created_at, updated_at | timestamptz | |

### `user_roles`
`(user_id uuid FK→users ON DELETE CASCADE, role_id smallint FK→roles)`, PK on both columns. Many-to-many, so a person can be both admin and trainer.

### `user_sessions` *(added beyond the prompt's list; required for revocable sessions)*
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | |
| user_id | uuid FK→users CASCADE | indexed |
| token_hash | bytea UNIQUE | SHA-256 of the session token |
| csrf_token_hash | bytea | |
| expires_at | timestamptz NOT NULL | indexed (cleanup) |
| revoked_at | timestamptz | |
| ip_hash | bytea | HMAC of IP, not raw |
| user_agent | text | truncated |
| created_at, last_seen_at | timestamptz | |

### `otp_codes`
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | |
| email_normalized | text NOT NULL | indexed with `created_at` |
| purpose | text CHECK in (`login`,`signup`,`email_change`) | |
| code_hash | bytea NOT NULL | HMAC-SHA256(code, pepper). **Never plaintext** |
| attempts | smallint NOT NULL default 0 | max 5 |
| expires_at | timestamptz NOT NULL | |
| consumed_at | timestamptz | single use |
| ip_hash | bytea | |
| created_at | timestamptz | |

Issuing a new code invalidates earlier unconsumed codes for the same email and purpose. Rows are purged after 24 h.

### `packages`
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | |
| code | text UNIQUE | `silver`, `gold`, `platinum` |
| name | text | `Silver` |
| tier_label | text | `Starter` / `Transform` / `Signature` |
| sessions | smallint NOT NULL | 12 / 24 / 24 |
| validity_days | smallint NOT NULL | 60 / 120 / 180 |
| price_minor | integer NOT NULL | 202800 / 360000 / 432000 |
| price_per_session_minor | integer NOT NULL | 16900 / 15000 / 18000 |
| currency | char(3) default `AED` | |
| ideal_for | text | brochure copy |
| is_most_popular | boolean | Gold = true |
| is_active | boolean | |
| display_order | smallint | |
| created_at, updated_at | | |

`CHECK (price_minor = sessions * price_per_session_minor)` guards against accidental price drift.

### `package_features`
`(id uuid PK, package_id FK→packages CASCADE, position smallint, label text)`, UNIQUE(`package_id`,`position`). Seeded verbatim from the brochure.

### `trainers`
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | |
| user_id | uuid FK→users UNIQUE NULL | staff login, optional |
| display_name | text NOT NULL | |
| bio | text | |
| qualifications | jsonb | **published only when `qualifications_verified_at` is set** |
| qualifications_verified_at | timestamptz | |
| specialties | text[] | |
| service_emirates | text[] | |
| photo_url | text | authorized media only |
| is_public | boolean default false | |
| created_at, updated_at | | |

### `leads`
One row per **person** interested in Lumora.

| Column | Type | Notes |
|---|---|---|
| id | uuid PK | |
| user_id | uuid FK→users NULL | linked when the person creates an account with the same email |
| full_name | text NOT NULL | |
| email | text NOT NULL | |
| email_normalized | text NOT NULL | indexed |
| phone_e164 | text NOT NULL | indexed |
| country | char(2) | ISO 3166-1 alpha-2 |
| emirate | text CHECK in (`dubai`,`abu_dhabi`,`sharjah`,`ajman`,`ras_al_khaimah`,`fujairah`,`umm_al_quwain`) NULL | indexed |
| area | text | preferred training area |
| status | `lead_status` enum NOT NULL default `NEW` | indexed |
| assigned_trainer_id | uuid FK→trainers NULL | indexed |
| first_source | text | `website`, `instagram`, `whatsapp`, `referral`, … |
| first_utm | jsonb | `{source, medium, campaign, term, content}` |
| first_referrer | text | |
| first_landing_page | text | |
| lost_reason | text | when `LOST` |
| converted_package_id | uuid FK→packages NULL | when `CONVERTED` |
| status_changed_at | timestamptz | |
| created_at, updated_at | | |

Indexes: `(status, created_at DESC)`, `(emirate)`, `(email_normalized)`, `(phone_e164)`, trigram GIN on `full_name` for admin search (`pg_trgm`).

Dedup rule: a submission matches an existing lead when `email_normalized` **or** `phone_e164` matches. The service resolves this inside a transaction with `SELECT … FOR UPDATE`.

`lead_status` enum: `NEW`, `CONTACTED`, `INTERESTED`, `BOOKING_REQUESTED`, `CONVERTED`, `LOST`.

### `bookings`
One row per **booking request submission**.

| Column | Type | Notes |
|---|---|---|
| id | uuid PK | |
| reference | text UNIQUE | human-friendly, e.g. `LUM-7K3Q9P` |
| lead_id | uuid FK→leads CASCADE | indexed |
| package_id | uuid FK→packages NULL | indexed; "not sure yet" allowed |
| fitness_goal | text | from a fixed list + "other" |
| preferred_schedule | jsonb | `{days: [...], time_windows: [...]}` |
| training_location_type | text CHECK in (`home`,`residential_gym`,`outdoor`,`undecided`) | |
| emirate, area | text | snapshot at submission time |
| notes | text | ≤ 1000 chars |
| status | text CHECK in (`submitted`,`in_review`,`confirmed`,`cancelled`) | customer-visible |
| utm | jsonb | last-touch |
| referrer, landing_page | text | |
| idempotency_key | text | UNIQUE with `lead_id` |
| ip_hash | bytea | |
| created_at, updated_at | | |

### `marketing_consents`
Append-only consent ledger.

| Column | Type | Notes |
|---|---|---|
| id | uuid PK | |
| lead_id | uuid FK→leads CASCADE | indexed |
| channel | text CHECK in (`email`,`whatsapp`,`phone`) | |
| granted | boolean NOT NULL | false = opt-out |
| consent_text_version | text NOT NULL | e.g. `2026-12-v1` |
| source | text | `booking_form`, `dashboard`, `admin`, `unsubscribe_link` |
| ip_hash | bytea | |
| created_at | timestamptz | the consent timestamp |

The current consent for a channel is the latest row for that `(lead_id, channel)`.

### `admin_notes`
`(id, lead_id FK→leads CASCADE, author_id FK→users SET NULL, body text ≤ 4000, created_at, updated_at)`. Internal only, never shown to customers.

### `testimonials`
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | |
| display_name | text | first name or anonymous label |
| is_sample | boolean NOT NULL default false | placeholders must be visibly labelled |
| goal | text | |
| duration_label | text | e.g. "10 weeks" (verified) |
| story | text | |
| verified_results | jsonb | only owner-verified metrics |
| package_id | uuid FK NULL | |
| trainer_id | uuid FK NULL | |
| before_media_url, after_media_url | text | authorized storage only |
| consent_reference | text NOT NULL for non-samples | pointer to the signed consent record (stored outside the DB/repo) |
| consent_obtained_at | timestamptz | |
| is_published | boolean default false | |
| display_order | smallint | |
| created_at, updated_at | | |

`CHECK (is_sample OR (consent_reference IS NOT NULL AND consent_obtained_at IS NOT NULL))`.

### `chat_conversations`
`(id, session_key_hash bytea, lead_id FK NULL, locale text CHECK in ('en','ar'), started_at, last_message_at, handed_off boolean)`

### `chat_messages`
`(id, conversation_id FK CASCADE indexed, role text CHECK in ('user','assistant','system'), content text, token_count int, created_at)`. Retention: 90 days (proposed, OQ-18).

### `activity_logs`
Append-only audit trail.

| Column | Type | Notes |
|---|---|---|
| id | bigint identity PK | |
| actor_user_id | uuid FK→users SET NULL | null = system / anonymous |
| action | text | `lead.created`, `lead.status_changed`, `lead.exported`, `auth.login`, `user.role_granted`, … |
| entity_type | text | |
| entity_id | uuid | indexed with `entity_type` |
| metadata | jsonb | before/after values. **No OTPs, tokens or full PII** |
| ip_hash | bytea | |
| created_at | timestamptz | indexed |

## Transactions

| Operation | Single transaction covers |
|---|---|
| Booking submission | lead upsert (FOR UPDATE) + booking insert + consent rows + activity log |
| OTP verify | attempt increment + consume + user upsert + session insert + activity log |
| Status change | lead update + activity log |
| Role change | user_roles change + revoke that user's sessions + activity log |

## Migration policy

- All schema changes go through Alembic. No manual production DDL.
- Each migration has a working `downgrade()`.
- Data seeds (roles, packages, package_features) are separate, idempotent data migrations.
- CI runs `upgrade head` → `downgrade base` → `upgrade head` against a fresh Postgres.

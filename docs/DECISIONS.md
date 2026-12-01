# Architecture Decision Records

Format: context → decision → consequences. Status: Proposed / Accepted / Superseded.

---

## ADR-001 — Monorepo rooted at the existing project folder
**Status:** Accepted (2026-12-01)
**Context:** The supplied material was in `E:\Lumora\reference`. The master prompt places `reference/` inside the monorepo.
**Decision:** The Git repository root is `E:\Lumora`. The GitHub repository is `MohamedAbdrabou12/LUMORA-ELITE-FITNESS` (created by the owner). `reference/` contents are git-ignored except its README.
**Consequences:** Reference files stay untouched in place. CI (`scripts/check-forbidden-files.sh`) fails if anything under `reference/` other than the README is ever tracked.

## ADR-002 — Customer media excluded from Git
**Status:** Accepted
**Decision:** Original and processed customer photos/videos never enter the public repo. Approved media goes to private object storage + CDN once consent is recorded.
**Consequences:** Local development uses placeholders. Production media needs a storage provider (OQ-15).

## ADR-003 — Backend organized by domain module
**Status:** Proposed
**Context:** The prompt suggests top-level `api/ models/ schemas/ services/ repositories/` folders.
**Decision:** Use `app/modules/<domain>/{router,service,repository,models,schemas}.py`, with `app/core` and `app/db` for shared infrastructure.
**Consequences:** Features stay in one folder and PRs touch fewer places. Layering is preserved. Documented deviation.

## ADR-004 — Pre-render public pages
**Status:** Proposed
**Context:** The required stack is a Vite + React SPA, but SEO is a core business need (local search for personal training in Dubai, etc.).
**Decision:** React Router v7 with build-time pre-rendering for public routes (`/`, `/about`, `/programs`, `/transformations`, `/contact`, `/booking`). Authenticated areas are client-rendered. No Node server is needed at runtime.
**Alternatives:** Plain SPA (poor SEO); Next.js (outside the prescribed stack).

## ADR-005 — Server-side sessions instead of JWT
**Status:** Proposed
**Decision:** Opaque random session token in an HttpOnly cookie, hashed in `user_sessions`, with a double-submit CSRF token.
**Consequences:** Instant revocation, nothing sensitive readable by JS, one DB lookup per authenticated request (indexed, cheap at this scale). Frontend and API must share a registrable domain.

## ADR-006 — Package catalogue lives in the database
**Status:** Proposed
**Decision:** Packages and features are seeded by an Alembic data migration from the brochure. The frontend reads them from `GET /api/v1/packages` (and from build-time data for pre-rendered pages).
**Consequences:** A single source of truth. Price changes need a reviewed migration, which matches the rule "never change prices without approval". A DB `CHECK` ensures total = sessions × per-session price.

## ADR-007 — No Redis, queue or cache at launch
**Status:** Proposed
**Decision:** Rate limits and OTP throttles are stored in PostgreSQL; email is sent in-process with FastAPI background tasks and a retry. Redis and a worker are introduced only when metrics justify them.
**Consequences:** Fewer moving parts. The rate limiter is behind an interface so it can be swapped.

## ADR-008 — Pluggable AI provider, grounded responses
**Status:** Proposed
**Decision:** A `ChatProvider` interface with a deterministic FAQ provider (always available) and an LLM provider (proposed: Anthropic Claude, latest model, chosen by config). A system prompt plus the verified knowledge base are injected server-side. Keys are never sent to the browser.
**Consequences:** Works without an API key. Swapping providers is a configuration change.

## ADR-009 — Money as integer minor units
**Status:** Accepted
**Decision:** Store AED amounts in fils (`integer`), with a currency code.

## ADR-010 — Phase 0 branch named `docs/phase-0-discovery`
**Status:** Accepted
**Context:** The prompt asks for a "dedicated feature branch for Phase 0". Phase 0 is documentation only.
**Decision:** Use the `docs/*` prefix, following the branching convention in GIT_WORKFLOW.md.

## ADR-011 — Pin the latest release of known-good majors
**Status:** Accepted (2026-12-01)
**Context:** The registry now has React Router 8, TypeScript 7, Vite 8 and Vitest 5. The documented architecture targets React Router 7.
**Decision:** Pin the latest patch of React Router 7.18, Vite 7.3, TypeScript 5.9, ESLint 9, React 19.1, Tailwind 4.3 and Vitest **4.1.12**. Vitest 3 had critical advisories (GHSA-5gmw-xhrv-c9v3, GHSA-82fw-gwwq-j7x9) that are fixed in 4.1.12. Exact versions only (no `^`). Major upgrades arrive as separate, reviewed Dependabot PRs.
**Consequences:** Predictable builds. `npm audit` reports 0 vulnerabilities at the time of writing. npm **11** is required (npm 10's arborist crashes resolving this tree). npm 11 also blocks package install scripts by default.

## ADR-012 — Native PostgreSQL 17 for local development (Docker deferred)
**Status:** Accepted (2026-12-01)
**Context:** PostgreSQL 17.4 with pgAdmin 4 is already installed on the development machine as a Windows service. Docker Desktop is not installed, and WSL (which it needs) is not enabled. Installing it requires admin rights and a restart.
**Decision:** Use the native PostgreSQL service for development and tests. `scripts/setup-local-db.ps1` creates separate owner (migrations) and app (runtime, DML-only) roles. CI uses a `postgres:17` service container with the same role split. Docker Compose is postponed until Docker is available, and is tracked in FEATURE_TRACKER.
**Consequences:** No system changes needed now. Dev/prod parity is kept by matching the PostgreSQL major version (17) and the role model.

## ADR-013 — Stacked branches while Phase 0 is in review
**Status:** Accepted (2026-12-01)
**Decision:** `feature/project-foundation` branches from `docs/phase-0-discovery`. Its PR targets the Phase 0 branch until Phase 0 merges, then it is retargeted to `main`. Nothing merges without owner approval.

## ADR-014 — Use the existing `Lumora_DB` with a dedicated `lumora` schema
**Status:** Accepted (2026-12-01)
**Context:** The owner already has `Lumora_DB` on the local PostgreSQL 17 server (pgAdmin label "Mohamed_PostgreSql 17" → `localhost:5432`, role `mohamed`) and asked that it be reused, not duplicated, and that existing data be preserved.
**Decision:** `scripts/setup-local-db.ps1` backs up `Lumora_DB` first, then creates schema `lumora` owned by `lumora_owner`, and sets `search_path = lumora, public` for the `lumora_owner` and `lumora_app` roles. All app tables and `alembic_version` live in `lumora`. Anything already in `public` is untouched. A separate `lumora_test` database is used for automated tests.
**Consequences:** Code stays schema-agnostic (unqualified names resolve via `search_path`). No destructive operations on the owner's database.

## ADR-015 — Store brochure claims verbatim; gate unverified ones
**Status:** Accepted (2026-12-01)
**Decision:** Package features are seeded exactly as printed. Each has `is_public`. Claims that need verification (currently "Certified Personal Trainer", OQ-03) are seeded `is_public = false`. The public API only returns public features. An admin can publish a claim once it is verified.

## ADR-016 — A web booking doesn't skip the "contacted" step
**Status:** Accepted (2026-12-01)
**Context:** API_DESIGN originally said any booking moves a `NEW` lead to `BOOKING_REQUESTED`. A first web booking means nobody at Lumora has spoken to the person yet.
**Decision:** New leads from the booking form start as `NEW`. A booking from an existing lead moves it to `BOOKING_REQUESTED` only if it is already `CONTACTED` or `INTERESTED`. `NEW` stays `NEW`, and `CONVERTED`/`LOST` are left for staff. Every automatic change is written to `activity_logs`. The booking itself is always `submitted` and is never shown as confirmed until staff confirm it.

## ADR-017 — Visual identity follows the owner's reference (lime), not the brochure (gold)
**Status:** Accepted (2026-12-02)
**Context:** The brochure uses black and champagne gold. The owner later supplied two reference designs (near-black with a lime accent) and asked for the same palette as the reference, not a generic black-and-gold look.
**Decision:** Colours are measured from the reference images (`docs/DESIGN_SYSTEM.md`): `#0D0D0D`/`#121212` surfaces, `#262626` borders, `#CDFF00` accent. Anton + Inter typography, self-hosted. A light theme is derived and contrast-checked. The references' brands, copy, photos and prices are not reused.
**Consequences:** The brochure stays the source of truth for **package data only**.

# Architecture Decision Records

Format: context → decision → consequences. Status: Proposed / Accepted / Superseded.

---

## ADR-001 — Monorepo rooted at the existing project folder
**Status:** Accepted (2026-12-01)
**Context:** The supplied material was in `E:\Lumora\reference`. The master prompt places `reference/` inside the monorepo.
**Decision:** The Git repository root is `E:\Lumora`. The repository is named `lumora-elite-fitness` on GitHub. `reference/` contents are git-ignored except its README.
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

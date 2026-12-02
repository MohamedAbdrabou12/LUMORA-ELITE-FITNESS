# Tasks

Legend: `[ ]` not started · `[~]` in progress · `[x]` done **and verified** · `[!]` blocked
Order = execution order. Evidence links to PRs/tests; a task is `[x]` only after merge + verification.
_Last updated: 2026-12-02._

## P0: Stabilization
- [x] **P0-01** (P0) Inventory repo, branches, stashes, worktrees, running services. *Evidence:* 2 stale worktrees removed after verifying 0 unique/uncommitted work; no stash; no orphaned servers.
- [x] **P0-02** (P0) Preserve the uncommitted booking work. *Files:* `frontend/src/features/booking/*`. *Evidence:* checkpoint commit `0422d70` on `feature/booking-flow`.
- [x] **P0-03** (P0) Fix lint failure in the booking form (impure `Date.now()` / refs during render). *Evidence:* `npm run lint` exit 0.
- [x] **P0-04** (P0) Verify PR #89 merged and its issues closed. *Evidence:* #89 MERGED; #21, #22, #23, #26 CLOSED.

## P1: Documentation & local foundation
- [~] **P1-01** (P0) Master docs: PROJECT_MASTER, PROJECT_ROADMAP, TASKS, DATABASE_STATUS, LOCAL_DEVELOPMENT, GITHUB_ISSUES_AUDIT, MEDIA_ASSETS_CATALOG. *Criteria:* verified facts only; merged. *Branch:* `docs/master-documentation`.
- [x] **P1-02** (P0) Local start/stop scripts. *Files:* `scripts/start-local.ps1`, `scripts/stop-local.ps1`. *Evidence:* stop → start run detached: exit 0, prerequisites/DB/migrations/API/site/proxy all OK; site served at http://localhost:5173.
- [x] **P1-03** (P0) Verify database and migrations. *Evidence:* `DATABASE_STATUS.md`; app role DML-only; revision `0002` head on Lumora_DB; 152 tests pass on lumora_test.
- [x] **P1-04** (P1) Folder organization. *Decision:* mapped, not moved (PROJECT_MASTER §9), to avoid breaking scripts and CI guards.

## P2: Website completion
- [x] **FE-01** (P0) Booking flow page (#24). *Files:* `features/booking/*`, `routes/booking.tsx`. *Deps:* bookings API ✅. *Criteria:* 3 steps, per-step validation, server field errors mapped, honeypot + fill time, stable idempotency key, success shows reference + "not confirmed", EN/AR, e2e (mocked API) + live test against the local DB. *Status:* ✅ merged in PR #91 (closes #24). 12 booking e2e runs (4 specs × 3 viewports) + 13 schema unit tests; live API contract checked through the dev proxy. Fixed a React element-reuse bug where step 2 "Continue" submitted the form.
- [x] **BE-05** (P1) `POST /api/v1/contact` (contact form → lead, source `contact_form`) + Contact page form (#27). *Criteria:* same validation, anti-spam, consent and audit as bookings; tests. *Status:* ✅ new `contact_messages` table (additive migration `0003`, applied to Lumora_DB after offline preview), endpoint + EN/AR form on `/contact`; 12 backend tests, 9 e2e runs (3 specs × 3 viewports), 7 unit tests.
- [ ] **FE-13** (P2) Localize client-side validation messages (booking + contact show English zod messages in Arabic mode). Also consider submit-time validation for the booking steps: an error appearing on blur can shift the Continue button mid-click.
- [ ] **BE-10** (P2) Admin API/UI to list contact messages per lead and mark them `handled` (part of FE-05 lead management).
- [ ] **FE-02** (P1) Login with email OTP (#30). *Criteria:* request → code → verify; resend timer (60 s); signup fields; errors; EN/AR; e2e.
- [ ] **FE-03** (P1) Customer dashboard (#31). *Criteria:* profile edit, own bookings + status, consent preferences, contact; route guard; e2e incl. isolation.
- [ ] **FE-04** (P1) Admin shell + overview analytics (#32, #33 UI). *Criteria:* role-guarded layout, KPI cards, package/source/emirate charts.
- [ ] **FE-05** (P1) Admin lead management (#34): list/filter/search/detail/status/notes/assignment/activity.
- [ ] **FE-06** (P1) CSV export button (#35 UI) → closes #35.
- [ ] **BE-06** (P1) Package & feature management API (admin, audited; prices validated by the DB check). Then **FE-07** admin package UI.
- [ ] **BE-07** (P2) Media assets & testimonials management API (#37) with consent gating; **FE-09** UI.
- [ ] **FE-08** (P2) Staff & trainer management (#36). [!] partially blocked: initial staff accounts (OQ-28).
- [ ] **FE-10** (P1) Privacy Policy & Terms pages (#29): structure + data-processing facts we can state; business terms marked pending. [!] final legal text needs owner/legal review (OQ-19, OQ-24).
- [ ] **FE-11** (P1) SEO (#28): sitemap.xml, robots.txt, canonical, OG image, LocalBusiness JSON-LD with verified details only.
- [ ] **FE-12** (P2) Motion system (#19) and BeforeAfter slider (#20 remainder).
- [ ] **AI-01** (P2) Chat knowledge base (#38): verified EN/AR facts only.
- [ ] **AI-02** (P2) Chat widget (#40) with **FAQ fallback** (works without AI); WhatsApp handoff.
- [!] **AI-03** (P3) AI provider backend (#39). Blocked: provider approval + API key (OQ-12).

## P3: Media
- [x] **MD-01** Process approved transformation photos. *Evidence:* `docs/MEDIA_INVENTORY.md`, PR #87; archive SHA-256 unchanged.
- [x] **MD-02** Marketing video (main, vertical, ads, web, poster, captions). *Evidence:* `docs/VIDEO_PRODUCTION.md`, PR #88; ffprobe + ebur128 verified.
- [ ] **MD-03** (P2) Arabic-caption video version. Needs an Arabic display font.
- [!] **MD-04** (P3) Replace motion edit with real footage when supplied.

## P4: Quality
- [ ] **QA-01** (P1) E2E journeys (#41): booking, OTP login, dashboard, admin, unauthorized access, mobile, themes, AR.
- [ ] **QA-02** (P1) Security review (#42): headers, IDOR tests, dependency audit, ZAP baseline against local.
- [ ] **QA-03** (P2) Performance (#43): Lighthouse ≥ 90 mobile on public pages.
- [ ] **QA-04** (P1) Accessibility (#44): axe scan of all pages, keyboard paths.

## P5: Deployment readiness (no deployment without owner approval)
- [!] **DP-01** Production config (#46): Dockerfiles/IaC. Blocked on hosting choice (OQ-15).
- [!] **DP-02** Deployment runbook (#47). Blocked on domain/hosting (OQ-09/15).
- [ ] **DP-03** (P2) Production readiness report (#48).
- [!] **DP-04** Docker Compose (#6). Deferred (ADR-012); optional.
- [!] **DP-05** Consent banner + analytics (#45). Needs GA4/Pixel IDs (OQ-14).

## Decisions needed from the owner
- [!] **DEC-01** Accent colour: keep **lime** (the two chat references) or switch to **gold/amber** (most of the 13 moodboard images + brochure)? One-file change.
- [!] **DEC-02** Business facts for publication: VAT, consultation fee, cancellation/rescheduling/freeze rules, trainer profiles & certifications, email/social links, legal entity (OQ-03, 05, 08, 22, 24).

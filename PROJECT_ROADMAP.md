# Project Roadmap

_Status verified 2026-12-02. Task-level detail: [TASKS.md](TASKS.md)._

| Phase | Objective | Priority | Status |
|---|---|---|---|
| 0 Discovery | Requirements, architecture, backlog | P0 | ✅ Done (#49) |
| 1 Foundation | Scaffolds, CI, DB, local DB integration | P0 | ✅ Done (#51, #60, #66, #86) |
| 2 Core backend | Packages, email, bookings, OTP auth, /me, admin, analytics, OpenAPI | P0 | ✅ Done (#68–#85) |
| 3 Design system | Measured tokens, themes, primitives, header/footer | P0 | ✅ Done (#84) · accent decision DEC-01 open |
| 4 Public website | Pages, booking, contact form, legal, SEO | P0/P1 | 🔵 Pages ✅ (#89); booking in progress; contact form, legal, SEO next |
| 5 Customer experience | OTP login UI, customer dashboard | P1 | ⚪ API ready |
| 6 Admin system | Shell, analytics UI, lead mgmt UI, CSV button, packages & media mgmt | P1 | ⚪ API mostly ready |
| 7 AI assistant | KB, widget with FAQ fallback, AI provider | P2 | ⚪ provider blocked (OQ-12) |
| Media | Photos, video | P1 | ✅ Done (#87, #88); AR captions + real footage later |
| 8 QA | E2E journeys, security, performance, accessibility | P1 | ⚪ |
| 9 Deployment prep | Config, runbook, readiness report | P2 | ⛔ hosting/domain decisions |

## Phase 4: Public website (current)
**Tasks:** FE-01 booking (#24), BE-05 + contact form (#27), FE-10 legal (#29), FE-11 SEO (#28), FE-12 motion (#19/#20).
**Dependencies:** bookings API ✅; legal text needs owner/legal review.
**Acceptance:** every page EN/AR, dark/light, no overflow at 390/810/1440 px, pre-rendered, Playwright journeys green; booking submits to the real DB locally.
**Deliverables:** merged PRs; issues closed with evidence.

## Phase 5: Customer experience
**Tasks:** FE-02 login (#30), FE-03 dashboard (#31). **Deps:** auth/customer APIs ✅.
**Acceptance:** OTP sign-up/login end to end locally (console email); customer sees only own data (e2e); CSRF on mutations.

## Phase 6: Admin system
**Tasks:** FE-04 shell + analytics (#32, #33), FE-05 leads (#34), FE-06 CSV (#35), BE-06/FE-07 packages, BE-07/FE-09 media & testimonials (#37), FE-08 staff (#36).
**Acceptance:** admin vs trainer scopes visible in the UI and enforced by the API; every mutation audited; CSV downloads.

## Phase 7: AI assistant
**Tasks:** AI-01 KB (#38), AI-02 widget with FAQ fallback (#40), AI-03 provider (#39, blocked).
**Acceptance:** answers only from the verified KB in EN/AR; refuses medical advice; WhatsApp/booking handoff; works with no AI key.

## Phase 8: QA
QA-01 E2E (#41), QA-02 security (#42), QA-03 performance (#43), QA-04 accessibility (#44). **Acceptance:** documented reports in `docs/TEST_REPORTS/`.

## Phase 9: Deployment preparation (no deploy without approval)
DP-01 config (#46), DP-02 runbook (#47), DP-03 readiness report (#48). **Blocked by:** hosting, domain, email provider choices.

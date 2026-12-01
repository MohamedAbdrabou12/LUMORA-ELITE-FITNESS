# Feature Tracker

Legend: ⚪ not started · 🔵 in progress · 🟡 in review (PR open) · ✅ merged · ⛔ blocked

Issue numbers for later phases: see the GitHub milestones (Phase 2–9, issues #8–#48).

A feature is ✅ only once it is merged after owner approval, with tests and docs complete.

| Phase | Feature | Branch | Issue | PR | Status |
|---|---|---|---|---|---|
| 0 | Repository bootstrap | `main` (initial commit) | — | — | ✅ |
| 0 | Discovery documentation & backlog | `docs/phase-0-discovery` | — | #49 | ✅ |
| 1 | Monorepo tooling (Prettier, ESLint, Ruff, mypy, EditorConfig, pre-commit) | `feature/project-foundation`, `chore/monorepo-tooling` | #2 | #51, #60 | ✅ |
| 1 | Frontend scaffold | `feature/project-foundation` | #3 | #51 | ✅ |
| 1 | Backend scaffold | `feature/project-foundation` | #4 | #51 | ✅ |
| 1 | Database foundation (models, migrations, seeds) | `feature/database-setup` | #5 | #66 | ✅ |
| 1 | Docker Compose | `chore/docker-compose` | #6 | | ⏸ deferred (ADR-012) |
| 1 | CI pipelines (frontend, backend + Postgres) | `feature/project-foundation` | #7 | #51 | ✅ |
| 2 | Packages API | `feature/packages-api` | #8 | #68 | ✅ |
| 2 | Email notifications | `feature/email-notifications` | #9 | #70 | ✅ |
| 2 | Email OTP auth | `feature/email-otp-auth` | #10 | #74 | ✅ |
| 2 | RBAC (permission matrix) | `feature/admin-leads-api` | #11 | #76 | ✅ |
| 2 | Lead capture API | `feature/lead-capture-api` | #12 | #71 | ✅ |
| 2 | Customer API | `feature/customer-api` | #13 | #75 | ✅ |
| 2 | Admin leads API | `feature/admin-leads-api` | #14 | #76 | ✅ |
| 2 | Booking receipt email | `feature/booking-received-email` | #77 | #78 | ✅ |
| 4 | Frontend API layer (typed clients, CSRF, booking validation, attribution) | `feature/frontend-api-layer` | #79 | #80 | ✅ |
| 3 | Design tokens & theming | `feature/design-tokens-theming` | #16 | | ⛔ OQ-31 (reference image) |
| 3 | UI primitives | `feature/ui-primitives` | | | ⚪ |
| 3 | Navigation & footer | `feature/navigation-footer` | | | ⚪ |
| 3 | Motion system | `feature/motion-system` | | | ⚪ |
| 3 | Media components | `feature/media-components` | | | ⚪ |
| 3 | i18n foundation | `feature/i18n-foundation` | | | ⚪ |
| 4 | Homepage | `feature/homepage` | | | ⚪ |
| 4 | Programs page | `feature/programs-page` | | | ⚪ |
| 4 | Booking flow | `feature/booking-flow` | | | ⚪ |
| 4 | About page | `feature/about-page` | | | ⚪ |
| 4 | Transformations gallery | `feature/transformations-gallery` | | | ⛔ OQ-01/02 (samples only) |
| 4 | Contact page | `feature/contact-page` | | | ⚪ |
| 4 | SEO foundation | `feature/seo-foundation` | | | ⚪ |
| 4 | Legal pages | `feature/legal-pages` | | | ⚪ |
| 5 | Login OTP UI | `feature/login-otp-ui` | | | ⚪ |
| 5 | Customer dashboard | `feature/customer-dashboard` | | | ⚪ |
| 6 | Admin shell | `feature/admin-shell` | | | ⚪ |
| 6 | Overview & analytics | `feature/admin-overview-analytics` | | | ⚪ |
| 6 | Lead management | `feature/admin-lead-management` | | | ⚪ |
| 6 | CSV export | `feature/admin-csv-export` | #35 | #81 (backend) | 🔵 UI pending |
| 6 | Users & trainers | `feature/admin-users-trainers` | | | ⚪ |
| 6 | Testimonials admin | `feature/admin-testimonials` | | | ⚪ |
| 7 | Chat knowledge base | `feature/chat-knowledge-base` | | | ⚪ |
| 7 | Chat backend | `feature/chat-backend` | | | ⚪ |
| 7 | Chat widget | `feature/chat-widget` | | | ⚪ |
| 8 | E2E journeys | `test/e2e-journeys` | | | ⚪ |
| 8 | Security review | `chore/security-review` | | | ⚪ |
| 8 | Web vitals | `refactor/performance-optimization` | | | ⚪ |
| 8 | Accessibility audit | `fix/a11y-audit` | | | ⚪ |
| 8 | Consent & analytics | `feature/consent-analytics` | | | ⚪ |
| 9 | Production config | `chore/production-config` | | | ⚪ |
| 9 | Deployment runbook | `docs/deployment-runbook` | | | ⚪ |
| 9 | Production readiness | `docs/production-readiness` | | | ⚪ |

# Development Roadmap

Each line in the phase tables is **one branch → one PR**, tracked as a GitHub issue under the phase milestone. Phases are sequential at the milestone level, but independent features inside a phase can proceed in parallel.

Dependencies on [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md) are noted as `⛔ OQ-xx`.

## Phase 0 — Repository & discovery *(current)*
| Branch | Deliverable |
|---|---|
| `main` (initial bootstrap commit) | README, policies, templates, hygiene CI, Dependabot |
| `docs/phase-0-discovery` | Overview, requirements, architecture, DB/API design, security plan, asset inventory, open questions, roadmap, tracking docs, GitHub backlog |

**Exit criteria:** owner approves the Phase 0 PR and answers 🔴 questions OQ-01, OQ-02 and OQ-30 (or accepts placeholders).

## Phase 1 — Foundation
| Branch | Deliverable |
|---|---|
| `chore/monorepo-tooling` | Root tooling, EditorConfig, Prettier, pre-commit hooks (ruff, gitleaks, forbidden files) |
| `feature/frontend-scaffold` | Vite + React + TS + Tailwind + Router + Query; ESLint, Vitest, Playwright skeleton |
| `feature/backend-scaffold` | FastAPI app factory, config, logging, error envelope, health endpoints, Ruff, mypy, Pytest |
| `feature/database-foundation` | Async SQLAlchemy, Alembic, initial models for all tables, seeds (roles, packages, features) |
| `chore/docker-compose` | Compose for frontend, backend, Postgres, Mailpit; health checks, volumes ⛔ OQ-30 |
| `chore/ci-pipelines` | CI for lint, type check, tests, build, migrations, `pip-audit`/`npm audit`, Docker build; Dependabot for npm and pip |

## Phase 2 — Core backend
| Branch | Deliverable |
|---|---|
| `feature/packages-api` | `GET /packages` from seeded data |
| `feature/email-notifications` | Email abstraction: console, SMTP, provider API |
| `feature/email-otp-auth` | OTP request/verify, sessions, CSRF, logout, rate limiting |
| `feature/rbac` | Roles, permission dependencies, permission test matrix |
| `feature/lead-capture-api` | `POST /bookings`, `POST /contact`, dedup, consent, attribution, anti-spam, idempotency |
| `feature/customer-api` | `/me`, `/me/bookings`, consents |
| `feature/admin-leads-api` | Lead list/detail/status/notes/assignment/activity |
| `docs/api-reference` | OpenAPI polish and examples |

## Phase 3 — Design system
| Branch | Deliverable |
|---|---|
| `feature/design-tokens-theming` | Colour, type and spacing tokens; dark (default) and light themes; theme toggle |
| `feature/ui-primitives` | Button, Card, Input, Select, Stepper, Dialog, Accordion, Badge, Skeleton, Toast |
| `feature/navigation-footer` | Responsive nav, mobile menu, footer, WhatsApp quick contact |
| `feature/motion-system` | Motion presets, scroll reveal, reduced-motion handling |
| `feature/media-components` | `ResponsiveImage`, `HeroVideo`, `BeforeAfter` slider; image/video processing scripts |
| `feature/i18n-foundation` | Dictionary i18n, RTL support ⛔ OQ-25 |

## Phase 4 — Public website
| Branch | Deliverable |
|---|---|
| `feature/homepage` | All 12 homepage sections ⛔ OQ-05, OQ-07, OQ-21 |
| `feature/programs-page` | Package cards, comparison, select → booking ⛔ OQ-08 |
| `feature/booking-flow` | Multi-step form wired to the API; confirmation |
| `feature/about-page` | Brand story, philosophy, services, trainers, locations, contact CTA ⛔ OQ-03, OQ-04, OQ-06 |
| `feature/transformations-gallery` | Verified stories + labelled samples ⛔ OQ-01, OQ-02 |
| `feature/contact-page` | WhatsApp, phone, contact form, email/social placeholders ⛔ OQ-22 |
| `feature/seo-foundation` | Pre-rendering, meta, OG, sitemap, robots, JSON-LD |
| `feature/legal-pages` | Privacy policy and terms (owner and legal review) ⛔ OQ-19, OQ-24 |

## Phase 5 — Customer experience
| Branch | Deliverable |
|---|---|
| `feature/login-otp-ui` | Login/sign-up with OTP entry, resend timer, errors |
| `feature/customer-dashboard` | Profile, bookings, status, package, contact, consent preferences |

## Phase 6 — Admin system
| Branch | Deliverable |
|---|---|
| `feature/admin-shell` | Protected layout, role-aware navigation |
| `feature/admin-overview-analytics` | KPIs, package/source/emirate stats |
| `feature/admin-lead-management` | List, filters, search, detail, status, notes, timeline, assignment |
| `feature/admin-csv-export` | Audited, injection-safe export |
| `feature/admin-users-trainers` | Staff and trainer management ⛔ OQ-28 |
| `feature/admin-testimonials` | Story management with consent fields |

## Phase 7 — AI assistant
| Branch | Deliverable |
|---|---|
| `feature/chat-knowledge-base` | Verified bilingual KB (packages, services, locations, policies once confirmed) |
| `feature/chat-backend` | Provider adapter, guardrails, streaming, limits, storage ⛔ OQ-12 |
| `feature/chat-widget` | Animated launcher and panel, RTL, handoff to booking and WhatsApp |

## Phase 8 — QA & optimization
| Branch | Deliverable |
|---|---|
| `test/e2e-journeys` | Playwright: navigation, packages, booking, OTP, dashboard, admin, unauthorized access, mobile, themes |
| `chore/security-review` | Audit, ZAP baseline, IDOR tests, headers |
| `refactor/performance-optimization` | Bundle and image optimization, Lighthouse ≥ 90 |
| `fix/a11y-audit` | WCAG 2.2 AA fixes |
| `feature/consent-analytics` | Consent banner; GA4/Pixel behind consent ⛔ OQ-14 |

## Phase 9 — Deployment preparation
| Branch | Deliverable |
|---|---|
| `chore/production-config` | Production Dockerfiles, compose/IaC, secrets handling ⛔ OQ-15 |
| `docs/deployment-runbook` | Domain, DNS, TLS, backups and restore, rollback, monitoring ⛔ OQ-09, OQ-16 |
| `docs/production-readiness` | Final readiness report |

**Production deployment happens only with the owner's explicit approval.**

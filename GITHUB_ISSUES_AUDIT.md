# GitHub Issues Audit

_Verified against GitHub on 2026-12-02: 49 issues total (#2–#48 backlog + #77, #79). **24 closed, 25 open** (updated after #91 and the contact-form PR). 37 PRs merged, 4 closed unmerged (incompatible dependency bumps, with reasons on each PR)._

## Closed (fix merged and verified)
| Issue | Title | PR | Evidence |
|---|---|---|---|
| #2 | Monorepo tooling | #51, #60 | pre-commit hooks all pass; CI |
| #3 | Frontend scaffold | #51 | CI frontend job |
| #4 | Backend scaffold | #51 | CI backend job |
| #5 | Database foundation | #66 | 47 tests on PostgreSQL in CI |
| #7 | CI pipelines | #51 | workflows green on `main` |
| #8 | Packages API | #68 | API tests vs brochure figures |
| #9 | Email notifications | #70 | SMTP/console/memory tests |
| #10 | Email OTP auth | #74 | lockout, expiry, CSRF, enumeration tests |
| #11 | RBAC | #76 | permission matrix tests |
| #24 | Booking flow | #91 | 4 e2e specs × 3 viewports, schema unit tests |
| #27 | Contact page + form | (contact-form PR) | `POST /contact`, 12 backend tests, 3 e2e specs × 3 viewports. Email/social links appear once OQ-22 is answered |
| #12 | Lead capture API (`POST /bookings`) | #71 | dedup, consent, rate-limit tests. *Note:* `POST /contact` from its title is tracked in #27 |
| #13 | Customer API | #75 | cross-user isolation test |
| #14 | Admin leads API | #76 | trainer-scope 404 tests |
| #15 | OpenAPI polish | #85 | `test_openapi.py` |
| #16–#18 | Design tokens, primitives, nav/footer | #84 | screenshots, 18 e2e |
| #21 | i18n foundation | #89 | dictionary parity test, RTL e2e |
| #22 | Homepage | #89 | e2e heading/overflow/pre-render |
| #23 | Programs page | #89 | e2e cards from API |
| #26 | Transformations gallery | #89 | approved media only |
| #77 | Booking receipt email | #78 | one-email-per-booking test |
| #79 | Frontend API layer | #80 | 24 unit tests |

## Open (27): status and next action
| Issue | Title | Category | Status | Next action / blocker |
|---|---|---|---|---|
| #28 | SEO foundation | frontend | ⚪ | sitemap/robots/OG/JSON-LD (FE-11) |
| #29 | Legal pages | frontend | ⛔ partial | Can build structure; final text needs owner/legal (OQ-19/24) |
| #30 | Login OTP UI | frontend | ⚪ | FE-02 |
| #31 | Customer dashboard | frontend | ⚪ | FE-03 |
| #32 | Admin shell | frontend | ⚪ | FE-04 |
| #33 | Admin overview analytics | frontend | 🔵 API ✅ (#83) | UI (FE-04) |
| #34 | Admin lead management | frontend | ⚪ API ✅ | FE-05 |
| #35 | Admin CSV export | frontend | 🔵 API ✅ (#81) | Download button (FE-06) |
| #36 | Admin users & trainers | full stack | ⛔ partial | Initial staff list (OQ-28) |
| #37 | Admin testimonials | full stack | ⚪ | BE-07 / FE-09 |
| #38 | Chat knowledge base | backend | ⚪ | AI-01 |
| #39 | Chat backend (AI) | backend | ⛔ | AI provider + key (OQ-12) |
| #40 | Chat widget | frontend | ⚪ | AI-02 (FAQ fallback first) |
| #19 | Motion system | frontend | ⚪ | FE-12 |
| #20 | Media components | frontend | 🔵 HeroVideo + responsive images done | BeforeAfter slider (FE-12) |
| #25 | About page | frontend | ⛔ partial | Page done; trainer profiles need verified info (OQ-03/04) |
| #41 | E2E journeys | test | ⚪ | QA-01 |
| #42 | Security review | security | ⚪ | QA-02 |
| #43 | Performance | refactor | ⚪ | QA-03 |
| #44 | Accessibility audit | a11y | ⚪ | QA-04 |
| #45 | Consent banner + analytics | security | ⛔ | GA4/Pixel IDs (OQ-14) |
| #46 | Production config | infra | ⛔ | Hosting choice (OQ-15) |
| #47 | Deployment runbook | docs | ⛔ | Domain/hosting (OQ-09/15) |
| #48 | Production readiness | docs | ⚪ | after QA |
| #6 | Docker Compose | infra | ⛔ deferred | ADR-012 (native PostgreSQL works) |

No duplicates or obsolete issues were found. #12's mention of `POST /contact` is tracked under #27.

## Dependency PRs closed without merging (with reasons on each)
#56 (React Router 8 node package alone, CI failed) · #62 (`@eslint/js` 10 on ESLint 9) · #63 (Node 26 types on a Node 22 runtime) · #69 (ESLint 10; `eslint-plugin-jsx-a11y` unsupported, CI failed).

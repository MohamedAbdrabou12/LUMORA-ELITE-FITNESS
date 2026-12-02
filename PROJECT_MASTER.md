# LUMORA — Project Master

**The single source of truth for the Lumora platform.** Detailed specifications live in `docs/`; this file summarizes them and links there. Status statements here are **verified** (2026-12-02), not intended.

> Companion files: [PROJECT_ROADMAP.md](PROJECT_ROADMAP.md) · [TASKS.md](TASKS.md) · [DATABASE_STATUS.md](DATABASE_STATUS.md) · [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md) · [GITHUB_ISSUES_AUDIT.md](GITHUB_ISSUES_AUDIT.md) · [MEDIA_ASSETS_CATALOG.md](MEDIA_ASSETS_CATALOG.md)

---

## 1. Business
**LUMORA — Elite Fitness & Lifestyle.** Tagline: **PERSONAL TRAINING, AT YOUR PLACE.**
One-on-one personal training delivered at the client's **home, residential gym or an outdoor location**, across the **UAE**. Priority markets: Dubai, Abu Dhabi, Sharjah, Ajman, Ras Al Khaimah, then the other emirates.

**Objective:** generate qualified leads and booking requests that convert into paid training packages.
**Contact (verified, public):** WhatsApp/phone **+971 55 161 2360**, `https://wa.me/971551612360`, `tel:+971551612360`.
**Audience:** UAE residents who want personal training without going to a commercial gym: busy professionals, people who want privacy and convenience, and anyone building a consistent routine.

### Packages (authoritative source: the brochure, `reference/Lumora_Luxury_Personal_Training_Brochure (1).pdf`)
| Package | Sessions | Validity | Per session | Total |
|---|---|---|---|---|
| Silver: Starter | 12 | 60 days | AED 169 | **AED 2,028** |
| Gold: Transform (Most Popular) | 24 | 120 days | AED 150 | **AED 3,600** |
| Platinum: Signature | 24 | 180 days | AED 180 | **AED 4,320** |

Features are stored **verbatim** in the database (`package_features`). The brochure's "Certified Personal Trainer" line is stored but **not published** until verified (ADR-015). A DB check guarantees `total = sessions × per-session price`. Prices change only through a reviewed migration or the admin (planned), never in frontend code (ADR-006).

### Unverified: kept unpublished until the owner confirms
VAT treatment · consultation fee/free consultation · cancellation, rescheduling, refunds, session-freeze rules · trainer names, bios and certifications · logo · email and social links · legal entity/trade licence · numeric results or durations of transformations.
Code enforces this: a frontend unit test fails if the copy mentions "certified", "free consultation", "guarantee", "VAT" or "refund". Email/social links render only when set in `frontend/src/content/site.ts`.

## 2. Brand & design
- **Visual reference:** two images the owner attached in chat (identical to `reference/3.png` and `reference/9.png`), within a 13-image moodboard in `reference/1.png`–`13.png` (file `4j.png` is #4). **Measured** palette: `#0D0D0D`/`#121212` surfaces, `#262626` borders, **`#CDFF00` lime accent**, white/grey text. Anton (display) + Inter (body), self-hosted. Dark default, contrast-checked light theme. Details: [docs/DESIGN_SYSTEM.md](docs/DESIGN_SYSTEM.md), ADR-017.
- **Open decision:** most moodboard images (and the brochure) use **gold/amber**, while the two chat references use **lime**. The accent is one token, so switching is a one-file change (`frontend/src/styles/app.css`). See [TASKS.md](TASKS.md) `DEC-01`.
- No other brand's names, logos, copy, photos, prices or invented statistics are reused.

## 3. Architecture (verified running locally)
| Layer | Technology | Notes |
|---|---|---|
| Frontend | React 19, React Router 7 (framework mode, `ssr:false` + pre-rendered public pages), Vite 8, TypeScript 5.9, Tailwind 4, TanStack Query, React Hook Form + Zod | `frontend/` |
| Backend | Python 3.12, FastAPI, SQLAlchemy 2.1 async, Pydantic 2, Alembic, structlog | `backend/`, modules under `app/modules/<domain>/{router,service,repository,models,schemas}` (ADR-003) |
| Database | PostgreSQL 17.4 (local Windows service) | `Lumora_DB`, schema `lumora`; least-privilege runtime role (ADR-014) |
| Email | Provider-agnostic (console dev / SMTP / memory tests) | Production provider pending (OQ-10) |
| CI | GitHub Actions: hygiene (gitleaks, forbidden files), backend (Ruff, mypy, pytest on PostgreSQL 17, pip-audit), frontend (format, ESLint, tsc, Vitest, build, Playwright ×3 viewports, npm audit) | `main` protected |

Full design: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/API_DESIGN.md](docs/API_DESIGN.md), [docs/DATABASE_DESIGN.md](docs/DATABASE_DESIGN.md), [docs/DECISIONS.md](docs/DECISIONS.md) (ADR-001 to ADR-017).

## 4. Functional requirements and status
Legend: ✅ done & verified · 🔵 in progress · ⚪ not started · ⛔ blocked on owner input

| Area | Requirement | Status |
|---|---|---|
| Public site | Home (12 sections), About, Programs/Packages, Transformations, Contact | ✅ (#89) |
| | Booking page (multi-step) | 🔵 implemented, tests pending (`feature/booking-flow`) |
| | Privacy Policy, Terms | ⚪ (drafts possible; legal content ⛔ OQ-19/24) |
| | Contact **form** (`POST /contact`) | ⚪ |
| | SEO (sitemap, robots, OG, JSON-LD) | ⚪ (titles/descriptions ✅) |
| Leads | Booking API: validation, dedup, consent ledger, UTM, rate limits, anti-spam, audit, receipt email | ✅ (#71, #78) |
| Auth | Email OTP, hashed codes, sessions, CSRF, origin check, RBAC | ✅ API (#74, #76) · ⚪ login UI |
| Customer | `/me`, own bookings, consents (API) | ✅ API (#75) · ⚪ dashboard UI |
| Admin | Leads list/detail/status/notes/assignment, analytics, CSV export (API) | ✅ API (#76, #81, #83) · ⚪ dashboard UI |
| | Package & media/testimonial management | ⚪ (API + UI) |
| Chatbot | Bilingual, grounded in verified KB, FAQ fallback, WhatsApp handoff | ⚪ (AI provider ⛔ OQ-12; FAQ fallback can ship first) |
| i18n | English + Arabic (RTL), typed dictionaries with parity test | ✅ (#89) |
| Themes | Dark default + light | ✅ (#84) |
| Responsive | Desktop/tablet/mobile; no horizontal overflow (tested) | ✅ for built pages |

## 5. Security & privacy (summary; details in [docs/SECURITY_PLAN.md](docs/SECURITY_PLAN.md))
- **Sessions:** server-side, SHA-256 hashed tokens, HttpOnly/Secure/SameSite=Lax cookies; double-submit CSRF; Origin allow-list.
- **OTP:** 6 digits, HMAC-stored, 10 min, single use, 5 attempts, cooldowns and rate limits; no account enumeration.
- **Access control:** default-deny RBAC; trainer scope enforced **in SQL** (out-of-scope → 404); customers see only their own data (verified email or linked account).
- **Abuse protection:** rate limits on bookings and OTP; honeypot and fill-time checks; idempotency.
- **Privacy:** IPs stored only as HMAC; logs redact secrets, emails and phones; audit log keeps PII out of its metadata; CSV export is formula-injection safe.
- **Repository hygiene:** public repo; gitleaks + forbidden-files CI. **Client photos and videos never enter Git** (ADR-002, enforced in CI).
- **Consent:** marketing opt-in per channel, default off; append-only ledger with wording version; opt-out from the dashboard.

## 6. Media & video (details: [MEDIA_ASSETS_CATALOG.md](MEDIA_ASSETS_CATALOG.md))
- 8 supplied photo composites: **6 used** (approved by the owner 2026-12-02), **#6 excluded** (another business's advert), **#7 held back** (third-party gym logo behind the subject). Overlays and unverified numeric claims are cropped out. Bodies are never edited. Originals are untouched (SHA-256 verified).
- **Video:** no footage supplied. A ~30 s motion edit of the approved stills plus an original synthesized music track (no licensing exposure); main, vertical, 15 s ads, web hero, poster and captions. All rendered and inspected (`docs/VIDEO_PRODUCTION.md`).

## 7. Quality bar (every PR)
Lint, types, unit, integration (PostgreSQL), E2E (Playwright ×3 viewports), audits, secret scan. Merge only when CI is fully green and the change is reviewed, carries no secrets or PII, has no destructive migration, and changes no unverified business claims. No force-push, no hook bypass. Workflow: [docs/DEVELOPMENT_WORKFLOW.md](docs/DEVELOPMENT_WORKFLOW.md).

## 8. Deployment requirements (not deployed; **owner approval required**)
Static frontend (pre-rendered HTML; host must map `/path` → `/path/index.html` and serve `__spa-fallback.html` for client routes), containerized FastAPI behind TLS with trusted proxy headers, managed PostgreSQL 17 (no public port), private object storage/CDN for client media, SMTP/API email provider, secrets in the host's secret store. Pending: domain (OQ-09), hosting (OQ-15), email provider (OQ-10).

## 9. Repository layout (actual)
```
E:\Lumora
├─ PROJECT_MASTER.md, PROJECT_ROADMAP.md, TASKS.md, DATABASE_STATUS.md,
│  LOCAL_DEVELOPMENT.md, GITHUB_ISSUES_AUDIT.md, MEDIA_ASSETS_CATALOG.md, README.md
├─ frontend/            React app (public/media/* = local, git-ignored client media)
├─ backend/             FastAPI app, Alembic migrations, tests (.env git-ignored)
├─ reference/           ORIGINALS (git-ignored): brochure, photo archive, design references
├─ media/exports/       Generated social/ad images + videos (git-ignored)
├─ scripts/             start/stop-local, setup-local-db, forbidden-files check, media/ pipelines
├─ docs/                Requirements, architecture, ADRs, design, test reports, changelog fragments
├─ backups/             Local DB backups (git-ignored)
└─ logs/, .run/         Local service logs and PIDs (git-ignored)
```
The suggested `assets/`, `media-production/` tree is **mapped rather than moved**: `reference/` = originals, `scripts/media/` = production scripts, `media/exports/` = exports, `frontend/public/media/` = website copies. Moving them would break documented commands and CI guards for no functional gain.

## 10. Known limitations & open decisions
See [TASKS.md](TASKS.md) (blocked items marked `[!]`) and [docs/OPEN_QUESTIONS.md](docs/OPEN_QUESTIONS.md).

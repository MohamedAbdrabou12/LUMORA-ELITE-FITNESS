# Architecture

Status: **Proposed (Phase 0)**. Decisions are recorded in [DECISIONS.md](DECISIONS.md).

## 1. System context

```
                  ┌──────────────────────────────┐
 Visitors ───────▶│  Frontend (React + Vite)     │  pre-rendered public pages,
 Customers        │  served as static assets     │  SPA for /dashboard, /admin
 Staff            └──────────────┬───────────────┘
                                 │ HTTPS, JSON, cookie session
                                 ▼
                  ┌──────────────────────────────┐        ┌─────────────────┐
                  │  Backend API (FastAPI)       │───────▶│ Email provider  │
                  │  /api/v1/*                   │        │ (SMTP / API)    │
                  │                              │───────▶│ AI provider     │
                  └──────────────┬───────────────┘        │ (pluggable)     │
                                 │ asyncpg                └─────────────────┘
                                 ▼
                  ┌──────────────────────────────┐        ┌─────────────────┐
                  │  PostgreSQL                  │───────▶│ Encrypted       │
                  │                              │        │ backups         │
                  └──────────────────────────────┘        └─────────────────┘
```

Single backend service, single database. No microservices, queues or caches at launch; they are introduced only when a measured need appears (ADR-007).

## 2. Monorepo layout

```
lumora/                         (repo: lumora-elite-fitness)
├── frontend/
│   ├── src/
│   │   ├── app/                router, providers (QueryClient, Theme, i18n)
│   │   ├── components/         design-system primitives (Button, Card, …)
│   │   ├── features/           vertical slices: booking/, auth/, packages/,
│   │   │                       transformations/, admin/, chat/, dashboard/
│   │   ├── pages/              route components (thin; compose features)
│   │   ├── layouts/            PublicLayout, DashboardLayout, AdminLayout
│   │   ├── hooks/              shared hooks
│   │   ├── services/           API client (fetch wrapper, CSRF, error mapping)
│   │   ├── content/            verified marketing copy & media manifest
│   │   ├── types/              shared TS types (generated from OpenAPI)
│   │   ├── utils/
│   │   └── styles/             Tailwind entry, design tokens (CSS variables)
│   ├── public/                 robots.txt, favicons, static media
│   └── tests/                  unit/component tests; e2e/ (Playwright)
├── backend/
│   ├── app/
│   │   ├── main.py             app factory, middleware, routers
│   │   ├── core/               config, logging, security, errors, rate limit
│   │   ├── db/                 engine, session, base model, seed
│   │   ├── modules/            one package per domain (see §4)
│   │   └── tests/
│   ├── alembic/
│   ├── requirements/           base.txt, dev.txt (pinned, hashed)
│   └── pyproject.toml          ruff, mypy, pytest config
├── infrastructure/             docker/, compose files, deploy notes
├── assets/                     approved, non-sensitive brand assets
├── reference/                  PRIVATE, git-ignored
├── docs/
├── scripts/
└── .github/
```

**Deviation from the master prompt (ADR-003):** the prompt lists `api/ models/ schemas/ services/ repositories/` as top-level backend folders. We group them **by domain module** instead (`modules/leads/{router,service,repository,models,schemas}.py`). Each feature then lives in one folder, which keeps PRs small and avoids cross-module coupling. The layering (router → service → repository → model) is unchanged.

## 3. Frontend

| Concern | Choice |
|---|---|
| Build | Vite |
| Routing | React Router v7. Public routes are **pre-rendered at build time** for SEO; `/login`, `/dashboard` and `/admin` are client-rendered (ADR-004) |
| Server state | TanStack Query |
| Forms | React Hook Form + Zod; schemas share field rules with the API |
| Styling | Tailwind CSS with design tokens as CSS custom properties; `data-theme="dark|light"` on `<html>` |
| Motion | Motion (Framer Motion). All animations honour `prefers-reduced-motion`. Heavy sections are lazy-loaded |
| i18n | Lightweight dictionary-based i18n with RTL support. Arabic first for the AI assistant |
| API types | Generated from the backend OpenAPI schema (`openapi-typescript`) so the two sides cannot drift |
| Code splitting | Route-level `lazy()`; admin and dashboard bundles never load on public pages |
| Media | `<picture>` with AVIF → WebP → JPEG, `srcset`, explicit dimensions, lazy below the fold |

### Video component contract

`HeroVideo` reads a **media manifest** (`src/content/media.ts`):

```ts
heroVideo: {
  desktop: { src: "/media/hero/hero-1080.mp4", type: "video/mp4" },
  mobile:  { src: "/media/hero/hero-720.mp4",  type: "video/mp4" },
  poster:  "/media/hero/hero-poster.avif",
  captions: "/media/hero/hero.en.vtt",
  fallbackImage: "/media/hero/hero-fallback.jpg",
}
```

Replacing the promotional video means swapping files (plus `scripts/encode-video.sh` for H.264/WebM variants). No component changes are needed. The video is muted, autoplays only when motion is allowed, and has play/pause controls and a text alternative.

## 4. Backend

### Module layout

```
app/modules/
├── auth/            OTP issue/verify, sessions, CSRF, current-user deps
├── users/           users, roles, profile
├── leads/           leads, lifecycle, dedup, attribution, notes
├── bookings/        booking requests
├── packages/        read-only package catalogue (seeded)
├── trainers/        trainer profiles, assignment
├── testimonials/    verified transformation stories + media references
├── chat/            assistant: provider adapter, knowledge base, conversations
├── admin/           admin-only aggregate endpoints, CSV export
├── analytics/       KPI queries
└── notifications/   email abstraction (console / SMTP / provider API)
```

Each module contains: `router.py` (HTTP only), `service.py` (business rules, transactions), `repository.py` (SQLAlchemy queries), `models.py` (ORM), `schemas.py` (Pydantic v2 I/O).

### Cross-cutting

| Concern | Approach |
|---|---|
| Config | `pydantic-settings`, environment-driven, validated at startup. Production refuses to boot with default secrets |
| DB | SQLAlchemy 2.x async + asyncpg; one `AsyncSession` per request; the service layer owns transaction boundaries |
| Migrations | Alembic; autogenerate plus manual review; CI runs upgrade → downgrade → upgrade |
| Errors | Domain exceptions → central handler → consistent error envelope (see API_DESIGN) |
| Logging | `structlog` JSON logs, request ID middleware, PII redaction processor |
| Rate limiting | Per-route limits (IP + identifier) kept in PostgreSQL at launch (ADR-007). Pluggable so Redis can replace it when scaling |
| Security headers | Middleware: HSTS, CSP, `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`, `frame-ancestors 'none'` |
| CORS | Explicit origin allow-list; credentials allowed only for those origins |
| API docs | OpenAPI at `/api/v1/docs`, disabled or protected in production |

## 5. Authentication flow

```
1. POST /api/v1/auth/otp/request {email, [name, phone] for sign-up}
   → generate 6-digit OTP (secrets module), store HMAC-SHA256(otp, server pepper),
     expires_at = now + 10 min; send email. Response is always 202 (no enumeration).
2. POST /api/v1/auth/otp/verify {email, code}
   → constant-time compare; attempts++; on success mark consumed,
     create session (random 256-bit token, store SHA-256 hash), set cookies:
       lumora_session  HttpOnly; Secure; SameSite=Lax; Path=/
       lumora_csrf     Secure; SameSite=Lax  (readable by JS, double-submit)
3. Authenticated requests send the cookie; mutating requests also send
   the X-CSRF-Token header matching lumora_csrf.
4. POST /api/v1/auth/logout → revoke session row, clear cookies.
```

Why server-side sessions rather than JWT (ADR-005): instant revocation (logout, role change, compromised account), no tokens in JS-accessible storage, and less to get wrong. Same-site deployment (`www` + `api` under one registrable domain) keeps the cookies first-party.

## 6. Media storage

- **Original customer media never goes into Git.**
- Approved, processed media (AVIF/WebP/JPEG variants) is stored in private object storage (e.g. S3-compatible or Cloudflare R2) and served through a CDN. Only assets with recorded consent are uploaded; `testimonials.consent_reference` links each one to its authorization record.
- Non-sensitive brand assets (logo, icons, stock/licensed imagery) may live in `frontend/public/` or `assets/`.
- `scripts/process-images.*` (Phase 3) produces responsive variants with natural corrections only: exposure, white balance, colour, sharpening, noise reduction and cropping. **No body reshaping, no generative edits.**

## 7. Environments

| Env | Purpose | Notes |
|---|---|---|
| local | Development | Docker Compose: frontend (Vite dev), backend (uvicorn --reload), postgres, mailpit (captures email) |
| ci | GitHub Actions | Ephemeral Postgres service container |
| staging | Pre-release verification | Mirrors production, non-public or password-protected |
| production | Live | Deployed only from a reviewed tag with owner approval. DB not publicly reachable |

The hosting provider is undecided (OQ-15). The architecture is portable: static frontend on a CDN plus a containerized API and managed PostgreSQL.

## 8. Integrations

| Integration | Purpose | Status |
|---|---|---|
| Transactional email (SMTP or Resend / Postmark / Amazon SES) | OTP and confirmations | Provider needed (OQ-10) |
| AI provider (default proposal: Anthropic Claude API) | Assistant | Approval + key needed (OQ-12) |
| Cloudflare Turnstile (optional) | Bot protection | Optional (OQ-13) |
| Google Analytics 4 / Meta Pixel | Marketing analytics | Inactive until IDs are supplied **and** a consent banner exists (OQ-14) |
| Object storage + CDN | Approved media | Provider needed (OQ-15) |
| WhatsApp (`wa.me` deep links) | Contact | Ready; no API integration |
| Domain + DNS + TLS | Production | Domain needed (OQ-09) |

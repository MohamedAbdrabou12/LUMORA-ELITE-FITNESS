# Requirements

Requirement IDs (`FR-…`, `NFR-…`) are referenced from issues, PRs and tests.

---

## Official packages

**Source of truth:** `reference/Lumora_Luxury_Personal_Training_Brochure (1).pdf` (3 pages, inspected 2026-12-01). The text below is transcribed **verbatim** from the brochure. Do not change prices or features without explicit owner approval.

### SILVER — STARTER
**12 Sessions | 60 Days — AED 2,028 (AED 169 / session)**

- 12 × 1-on-1 Personal Training Sessions
- Training at Home / Residential Gym / Outdoor Location
- Certified Personal Trainer ⚠️ *see OQ-03*
- Initial Fitness Assessment
- Personalized Workout Plan
- Basic Mobility & Flexibility Guidance
- Lifestyle & Nutrition Guidance
- WhatsApp Trainer Support

*Ideal for:* Clients who want to start building a consistent fitness routine.

### GOLD — TRANSFORM • MOST POPULAR
**24 Sessions | 120 Days — AED 3,600 (AED 150 / session)**

- 24 × 1-on-1 Personal Training Sessions
- Training at Your Location
- Certified Personal Trainer ⚠️ *see OQ-03*
- Initial + Progress Fitness Assessment
- Personalized Training Program
- Strength + Mobility + Conditioning
- Lifestyle & Nutrition Guidance
- Progress Tracking
- Regular Trainer Check-ins
- WhatsApp Support
- Flexible Session Scheduling

*Ideal for:* Clients committed to long-term progress and lifestyle change.

### PLATINUM — SIGNATURE
**24 Sessions | 180 Days — AED 4,320 (AED 180 / session)**

- Premium 1-on-1 Personal Training
- Priority Trainer Selection
- Comprehensive Fitness Assessment
- Fully Customized Training Program
- Strength + Mobility + Conditioning
- Personalized Lifestyle Guidance
- Nutrition Guidance
- Detailed Progress Tracking
- Regular Progress Reviews
- Priority Support
- Flexible Scheduling
- Session Freeze Option

*Ideal for:* Clients looking for a more personalized, premium wellness experience.

### Comparison (brochure page 3)

| Package | Sessions | Validity | Per session | Total |
|---|---|---|---|---|
| Silver | 12 | 60 days | AED 169 | AED 2,028 |
| Gold | 24 | 120 days | AED 150 | AED 3,600 |
| Platinum | 24 | 180 days | AED 180 | AED 4,320 |

Arithmetic check: 12 × 169 = 2,028 ✓ · 24 × 150 = 3,600 ✓ · 24 × 180 = 4,320 ✓

### Differences between the master prompt and the brochure

The brochure is authoritative. These items are in the brochure but missing from (or reworded in) the master prompt:

| Package | Brochure item | Master prompt |
|---|---|---|
| All | "Certified Personal Trainer" | Not listed. This is a qualification claim and needs verification (OQ-03) |
| Silver | "Training at Home / Residential Gym / Outdoor Location" | Not listed |
| Silver | "**Basic** Mobility & Flexibility Guidance" | "Mobility and flexibility guidance" |
| Gold | "Training at Your Location", "Lifestyle & Nutrition Guidance" | Not listed |
| Gold | "Flexible **Session** Scheduling" | "Flexible scheduling" |
| Platinum | "Strength + Mobility + Conditioning" | Not listed |
| All | "Ideal for" statements | Not listed |

Other brochure copy that can be reused: *"Train with purpose."*, *"A clear path to consistent progress."*, *"Your routine. Your space. Your progress."*, *"Personal training designed to fit into your lifestyle."*, *"Mobile • Doorstep • Wellness & Personal Training"*.

Package data will be **seeded through an Alembic data migration** and served from the API, so it is never duplicated in frontend code.

---

## Functional requirements

### Public website (FR-WEB)

| ID | Requirement |
|---|---|
| FR-WEB-01 | Routes: `/`, `/about`, `/programs`, `/transformations`, `/booking`, `/contact`, `/login`, `/dashboard`, `/admin` |
| FR-WEB-02 | Homepage sections: cinematic hero (headline, copy, primary + secondary CTA, video/image), brand intro, value proposition, benefits, training locations, transformation stories, package comparison, how it works, trainer introduction, FAQ, final CTA, footer |
| FR-WEB-03 | Hero video component that can be swapped without code changes (config-driven source, poster, mobile variant, captions track, accessible controls, image fallback, `prefers-reduced-motion` respected) |
| FR-WEB-04 | Programs page: all three packages with price, sessions, validity, features, comparison table, "select package" CTA that pre-fills the booking form. Gold highlighted as **Most Popular** |
| FR-WEB-05 | Transformations page: only verified, consented stories. Sample placeholders are visibly labelled "Sample — not a real client" |
| FR-WEB-06 | About page: story, philosophy, services, trainers, locations. Qualifications shown only after verification |
| FR-WEB-07 | Contact page: WhatsApp, phone, contact form. Email and social links appear only once supplied (no invented URLs) |
| FR-WEB-08 | Responsive navigation with Home, About, Programs, Transformations, Contact, Book Now, theme toggle, Customer login |
| FR-WEB-09 | Dark theme by default; fully designed light theme; preference persisted |
| FR-WEB-10 | Persistent WhatsApp quick-contact affordance |
| FR-WEB-11 | No claim of a free consultation, discount, guarantee or extra benefit unless the owner confirms it |

### Booking & leads (FR-LEAD)

| ID | Requirement |
|---|---|
| FR-LEAD-01 | Multi-step booking form, no account required |
| FR-LEAD-02 | Fields: full name, email, phone, country, emirate, preferred training area, fitness goal, preferred package, preferred schedule, notes, marketing consent (opt-in, unticked by default) |
| FR-LEAD-03 | Client and server validation (Zod / Pydantic); phone normalized to E.164 |
| FR-LEAD-04 | Every valid submission is stored in PostgreSQL in a single transaction (lead upsert + booking + consent + activity log) |
| FR-LEAD-05 | Duplicate detection: match an existing lead by normalized email or phone and attach the new booking to it. Repeated identical submissions within 10 minutes are idempotent |
| FR-LEAD-06 | Anti-spam: honeypot field, minimum fill time, per-IP and per-email rate limits, optional Cloudflare Turnstile |
| FR-LEAD-07 | Attribution: `utm_source/medium/campaign/term/content`, referrer, landing page, captured on first touch and stored per lead (first touch) and per booking (last touch) |
| FR-LEAD-08 | Consent records with timestamp, wording version, source and IP hash |
| FR-LEAD-09 | Confirmation screen, plus an optional confirmation email (transactional, not marketing) |
| FR-LEAD-10 | Lead lifecycle statuses: `NEW`, `CONTACTED`, `INTERESTED`, `BOOKING_REQUESTED`, `CONVERTED`, `LOST`. Every transition is logged |
| FR-LEAD-11 | No automated marketing messages. Marketing only to opted-in contacts, with opt-out honoured |

### Authentication (FR-AUTH)

| ID | Requirement |
|---|---|
| FR-AUTH-01 | Passwordless email OTP. Registration needs full name, email and phone; phone is a contact field only (no SMS) |
| FR-AUTH-02 | OTP: 6 digits from a CSPRNG, stored as a keyed hash, 10-minute expiry, single use, max 5 attempts, 60 s resend cooldown, per-email and per-IP rate limits |
| FR-AUTH-03 | Sessions: opaque random token in an `HttpOnly; Secure; SameSite=Lax` cookie, hashed in the DB, expiring, revocable. CSRF protection on state-changing requests |
| FR-AUTH-04 | Logout revokes the server-side session |
| FR-AUTH-05 | Roles: `customer`, `trainer`, `admin`. Staff accounts are provisioned by an admin, never self-registered |
| FR-AUTH-06 | Responses do not reveal whether an email is registered (no account enumeration) |
| FR-AUTH-07 | Email delivery via a configurable provider (console in dev, SMTP/API in production) |

### Customer dashboard (FR-CUST)

| ID | Requirement |
|---|---|
| FR-CUST-01 | View profile; update allowed fields (name, phone, marketing consent). Email change requires OTP re-verification |
| FR-CUST-02 | View own booking requests, status and selected package |
| FR-CUST-03 | Contact the business (WhatsApp / phone links) |
| FR-CUST-04 | Strict ownership checks: customers only ever see their own data |

### Admin (FR-ADMIN)

| ID | Requirement |
|---|---|
| FR-ADMIN-01 | Overview KPIs: total, new, contacted, interested, booking-requested, converted and lost leads; booking requests |
| FR-ADMIN-02 | Statistics by package, source/campaign and emirate |
| FR-ADMIN-03 | Lead list with search (name/email/phone), filters (status, emirate, package, source, date range), sorting, pagination |
| FR-ADMIN-04 | Lead detail: contact info, bookings, consent history, internal notes, status changes, activity timeline |
| FR-ADMIN-05 | CSV export of the filtered lead list (admin only, audit-logged, CSV-injection-safe) |
| FR-ADMIN-06 | RBAC: **admin** has full access; **trainer** sees only assigned leads, can add notes and update status, and cannot export or manage users |
| FR-ADMIN-07 | Staff user management (admin only) |

### AI assistant (FR-AI)

| ID | Requirement |
|---|---|
| FR-AI-01 | Animated, distinctive launcher on every public page; smooth open/close; mobile-friendly; never covers key CTAs |
| FR-AI-02 | Answers about services, packages, locations and booking, in English and Arabic (RTL) |
| FR-AI-03 | Grounded only in a verified knowledge base (`backend/app/chat/knowledge/`). Must not invent prices, discounts, policies, qualifications or results |
| FR-AI-04 | No medical diagnosis or treatment advice; such questions go to a medical professional and WhatsApp |
| FR-AI-05 | Hands off to booking or WhatsApp |
| FR-AI-06 | Provider-agnostic adapter; API keys server-side only; rate-limited; conversations stored with a retention limit |
| FR-AI-07 | A deterministic FAQ fallback works when no AI provider is configured |

---

## Non-functional requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-01 | Performance | Mobile Lighthouse ≥ 90; LCP < 2.5 s, CLS < 0.1, INP < 200 ms on 4G; initial JS < 200 KB gzip on public routes |
| NFR-02 | Accessibility | WCAG 2.2 AA; full keyboard support; `prefers-reduced-motion`; contrast checked in both themes |
| NFR-03 | SEO | Pre-rendered public pages, per-route titles and meta, Open Graph, canonical URLs, sitemap, robots.txt, `LocalBusiness` JSON-LD with verified details only |
| NFR-04 | Security | OWASP ASVS L2 controls where applicable. See [SECURITY_PLAN.md](SECURITY_PLAN.md) |
| NFR-05 | Privacy | UAE PDPL-aligned: purpose limitation, consent, access/erasure on request, retention limits |
| NFR-06 | Reliability | Health checks; daily DB backups with a tested restore; idempotent lead submission |
| NFR-07 | Maintainability | Typed code on both sides, layered backend, feature-based frontend, ≥ 80 % backend line coverage on services |
| NFR-08 | i18n | English first. Arabic (RTL) at least for the AI assistant; the site structure is ready for full Arabic |
| NFR-09 | Observability | Structured JSON logs with request IDs; no PII or secrets in logs |
| NFR-10 | Browser support | Last 2 versions of Chrome, Safari (iOS + macOS), Edge, Firefox, Samsung Internet |

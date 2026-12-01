# Security & Privacy Plan

Status: **Proposed (Phase 0)**. Reviewed in every PR and audited in Phase 8.

> This plan aims to align with the UAE **Federal Decree-Law No. 45 of 2021 on the Protection of Personal Data (PDPL)** and UAE telecom marketing rules. It is an engineering plan, **not legal advice**. The owner should confirm obligations with a UAE legal adviser before launch (OQ-19), especially for customers in DIFC or ADGM free zones, which have their own data-protection laws.

## 1. Threat model (summary)

| Asset | Threat | Primary controls |
|---|---|---|
| Lead / customer PII | Scraping, IDOR, SQLi, leaked exports | Server-side authZ on every query, ORM parameters, audited admin-only export, TLS, DB not public |
| Admin dashboard | Account takeover | OTP login, short session TTL for staff, session revocation, rate limits, audit log, optional IP allow-list / second factor (OQ-17) |
| OTP flow | Brute force, enumeration, email bombing | 6-digit HMAC-hashed codes, 5 attempts, 10 min expiry, cooldowns, per-IP and per-email limits, uniform responses |
| Booking form | Spam, bots, flooding | Honeypot, min fill time, rate limits, optional Turnstile, idempotency |
| AI assistant | Prompt injection, cost abuse, hallucinated claims | Server-side keys, grounded knowledge base, refusal rules, per-IP/message caps, output does not drive actions |
| Repository | Secret or customer-data leaks | `.gitignore`, gitleaks CI, push protection, forbidden-files check, review checklist |
| Supply chain | Malicious or vulnerable deps | Pinned lockfiles, Dependabot, `npm audit` / `pip-audit` in CI, minimal deps |

## 2. Controls

### Authentication & sessions
- Passwordless email OTP (see [ARCHITECTURE §5](ARCHITECTURE.md#5-authentication-flow)).
- OTP: CSPRNG (`secrets.randbelow`), stored as `HMAC-SHA256(code, OTP_PEPPER)`, constant-time compare, single use, 10 min TTL, 5 attempts, 60 s resend cooldown. Codes are never logged.
- Sessions: 256-bit random token, SHA-256 hash stored. Cookie is `HttpOnly; Secure; SameSite=Lax`. Customers: 7-day TTL. Staff: 12-hour TTL with re-auth.
- CSRF: double-submit token checked on all state-changing authenticated requests, plus `Origin`/`Referer` validation.
- Role changes and deactivation revoke all of that user's sessions.

### Authorization
- Default deny. Every route declares a required role through a FastAPI dependency.
- Object-level checks live in the **repository query** (`WHERE lead.assigned_trainer_id = :trainer_id`), not just the router.
- Automated permission tests for every admin endpoint × role.

### Input & output
- Pydantic v2 strict models with length limits on every string; Zod on the client mirrors them.
- SQLAlchemy only; no string-built SQL.
- React escapes output by default. `dangerouslySetInnerHTML` is banned through a lint rule. AI responses are rendered as plain text or sanitized markdown.
- CSV export neutralizes formula injection (prefixes `= + - @ \t \r` with `'`).

### Transport & headers
- HTTPS only, HSTS (preload after launch is confirmed stable).
- CSP: `default-src 'self'`; scripts from self only. Analytics domains are added only once enabled with consent.
- `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy` minimal, `frame-ancestors 'none'`.
- CORS: explicit origins from config, credentials only for those.

### Secrets
- Supplied by environment or the hosting platform's secret store only. Production refuses to boot with placeholder values.
- Separate secrets per environment. Rotated on staff changes or suspected exposure.
- CI uses GitHub Actions secrets and never prints them.

### Logging & audit
- Structured logs with request IDs. A redaction processor masks emails, phones and tokens.
- `activity_logs` records logins, status changes, notes, exports, role grants and consent changes.

### Infrastructure
- DB reachable only from the API network; no public port in production.
- Least-privilege DB user for the app; a separate migration user.
- Containers run as non-root with minimal base images.
- Daily encrypted backups, 30-day retention, quarterly restore test (OQ-16).

## 3. Privacy

### Data minimization
Personal data collected: name, email, phone, country, emirate/area, fitness goal, schedule preference, package interest, free-text notes, consent records. **No** date of birth, ID numbers, health records, body measurements or photos through the website in Phase 1.

The free-text notes field warns users not to include medical details. Health screening (PAR-Q) is done offline by trainers unless the owner decides otherwise (OQ-20).

### Consent & marketing
- Marketing consent is **opt-in, per channel, unticked by default**, and separate from submitting the booking.
- Responding to the visitor's own booking request is a service communication, not marketing.
- Every consent change is appended to `marketing_consents` with timestamp, wording version and source.
- Opt-out: available in the dashboard, through a signed unsubscribe link in any marketing email, or on request through WhatsApp (staff record it in the admin panel).
- **No bulk or unsolicited messages.** Nothing automated is sent to customers during development.

### Analytics & cookies
- Only strictly necessary cookies (session, CSRF, theme) at launch.
- GA4 / Meta Pixel load only after the visitor accepts a consent banner **and** IDs are configured.

### Data subject rights
- Access/export of a person's data (admin tool, Phase 6).
- Erasure: delete or anonymize the lead, its bookings, notes and chat messages, keeping a minimal audit entry with no PII.

### Retention (proposed — owner to confirm, OQ-18)
| Data | Retention |
|---|---|
| OTP codes | 24 hours |
| Expired / revoked sessions | 30 days |
| Leads never converted (`LOST` / inactive) | 24 months after last activity, then anonymized |
| Customers | Duration of relationship + 5 years, or as legally required |
| Chat transcripts | 90 days |
| Activity logs | 24 months |
| Backups | 30 days rolling |

### Customer media
- Before/after photos are published only with **written consent** (scope: website + social, revocable). The consent reference is stored in `testimonials.consent_reference`; the signed document is kept outside this repository.
- Edits are limited to natural corrections. No body reshaping. Faces can be cropped or blurred on request.
- Original archives never enter Git (`reference/` is ignored; CI enforces this).

## 4. Verification
- Phase 8 security review: dependency audit, OWASP ZAP baseline scan against staging, manual authZ/IDOR testing, header check, secret scan of full history.
- Every PR: gitleaks, forbidden-files check, review checklist §3.

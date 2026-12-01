# Open Questions

Business information needed from the owner. Anything unanswered is shown on the site as a **clearly marked placeholder** or left out. **Nothing here will be invented.**

Status: 🔴 blocks a phase · 🟠 needed before launch · 🟢 nice to have

## Content & claims

| ID | Question | Blocks | Status |
|---|---|---|---|
| OQ-01 | Are any of the 8 transformation images genuine **Lumora** clients trained by Lumora? Image #6 is visibly another business's advert (JR Fitness / @fareed bin majeed). See [ASSET_INVENTORY.md](ASSET_INVENTORY.md) | Phase 4 Transformations | 🔴 |
| OQ-02 | For each genuine client: is there **written consent** for website and marketing use? What name or alias, goal, duration and **verified** results may be shown? | Phase 4 | 🔴 |
| OQ-03 | The brochure says **"Certified Personal Trainer"**. Which certifications do the trainers hold (e.g. REPs UAE, ACE, NASM), and can we cite them? | Phase 4 About/Trainers | 🟠 |
| OQ-04 | Trainer roster: names, photos, bios, specialties, languages, emirates served — and consent to publish | Phase 4 Trainers | 🟠 |
| OQ-05 | Is the initial consultation or assessment **free**, paid, or part of the package? (We will not claim "free" unless confirmed.) | Phase 4 Hero/CTA | 🟠 |
| OQ-06 | Brand story and philosophy: founding year, founder, mission. What may be said about the founder? | Phase 4 About | 🟠 |
| OQ-07 | Service area: all emirates at launch, or Dubai first? Any travel surcharge or area exclusions? | Phase 4 Locations, booking form | 🟠 |
| OQ-08 | Policies: are prices **VAT-inclusive**? Cancellation/rescheduling notice, refunds, the Platinum **session freeze** rules, what happens to unused sessions after validity, payment methods | Phase 4 Programs/FAQ | 🟠 |
| OQ-21 | FAQ content: which questions should be answered, and with what verified answers? (We will draft questions only.) | Phase 4 FAQ | 🟠 |
| OQ-22 | Business email address, Instagram, Facebook, TikTok URLs (placeholders until supplied) | Phase 4 Contact/Footer | 🟠 |
| OQ-23 | Business hours / response times for WhatsApp | Phase 4 Contact | 🟢 |
| OQ-24 | Legal entity name and trade licence (for the footer, privacy policy and LocalBusiness schema) | Phase 9 | 🟠 |
| OQ-25 | Should the whole website be bilingual (Arabic + English) at launch, or only the AI assistant? | Phase 3 i18n scope | 🟠 |

## Brand & media

| ID | Question | Blocks | Status |
|---|---|---|---|
| OQ-11 | Logo in vector format (SVG/AI/PDF)? Brand fonts? If none, we propose an original wordmark treatment | Phase 3 | 🟠 |
| OQ-26 | Promotional video ETA and format; does it include music (licence) or speech (captions)? | Phase 4 Hero | 🟢 |
| OQ-27 | Can we use licensed stock photography as an interim for lifestyle imagery? | Phase 4 | 🟠 |

## Technical & operations

| ID | Question | Blocks | Status |
|---|---|---|---|
| OQ-09 | Domain name (purchased?) and DNS provider | Phase 9 | 🟠 |
| OQ-10 | Transactional email provider preference (Google Workspace SMTP, Resend, Postmark, Amazon SES)? Sender address? | Phase 2 production OTP | 🟠 |
| OQ-12 | AI assistant: approve **Anthropic Claude API** as the provider (proposed) and budget per month? | Phase 7 | 🟠 |
| OQ-13 | Use Cloudflare Turnstile for bot protection? | Phase 4 | 🟢 |
| OQ-14 | GA4 Measurement ID and Meta Pixel ID (activated only with a consent banner) | Phase 8 | 🟢 |
| OQ-15 | Hosting preference/budget (e.g. Cloudflare Pages + Fly.io/Render/Railway + managed Postgres, or a UAE region such as AWS me-central-1 for data residency) | Phase 9 | 🟠 |
| OQ-16 | Backup retention requirements | Phase 9 | 🟢 |
| OQ-17 | Admin login hardening: is email OTP enough for admins, or add TOTP / IP allow-listing? | Phase 6 | 🟢 |
| OQ-18 | Confirm the proposed data-retention periods in [SECURITY_PLAN.md](SECURITY_PLAN.md#retention-proposed--owner-to-confirm-oq-18) | Phase 8 | 🟠 |
| OQ-19 | Has a UAE legal adviser reviewed PDPL / marketing-consent obligations and the privacy policy text? | Launch | 🟠 |
| OQ-20 | Should the booking form include a health-screening (PAR-Q) step? (Proposed: no; do it offline to avoid storing health data) | Phase 4 | 🟢 |
| OQ-28 | Who are the admin and trainer users at launch (email addresses to provision)? | Phase 6 | 🟠 |
| OQ-29 | Is a software **licence** wanted for this public repository? (Currently: all rights reserved, no licence file) | — | 🟢 |
| OQ-30 | ~~Docker Desktop is not installed.~~ **Resolved (ADR-012):** native PostgreSQL 17 + pgAdmin used; Docker optional later | Phase 1 | ✅ |
| OQ-31 | Visual reference image: the ChatGPT share link cannot be opened without a logged-in session. Please upload the image file directly | Phase 3 design system | 🔴 |
| OQ-32 | PostgreSQL superuser password is needed once, to run `scripts/setup-local-db.ps1` in your own terminal | Phase 1 DB verification | 🔴 |

# Project Overview

## The business

**LUMORA — Elite Fitness & Lifestyle**
*Personal training, at your place.*

Lumora provides **one-on-one personal training delivered to the client**:

- at home (doorstep),
- in a residential/building gym, or
- at an outdoor location.

The business operates across the **United Arab Emirates**. Priority markets, in order: Dubai, Abu Dhabi, Sharjah, Ajman, Ras Al Khaimah, then the other emirates.

Public contact: WhatsApp / phone **+971 55 161 2360**.

## The product

Lumora's main commercial objective:

> **Generate qualified leads and booking requests that convert into paid training packages.**

The platform therefore has four parts:

1. **Marketing website.** Premium, cinematic, bilingual-ready, SEO-optimized. It builds trust and presents the three packages.
2. **Lead and booking capture.** Low-friction, multi-step booking requests that need no account. Source/UTM attribution and consent records are kept for every submission.
3. **Operations back office.** Admin and trainer dashboards that move leads through a pipeline (NEW → CONTACTED → INTERESTED → BOOKING_REQUESTED → CONVERTED / LOST), with notes, activity history and export.
4. **Customer self-service and AI assistant.** Passwordless customer accounts, plus a bilingual assistant that answers verified questions and directs people to booking or WhatsApp.

## Out of scope for the first release

These are deliberately excluded to avoid premature complexity. Each can be added later.

- Online payment (packages are sold after a human conversation)
- Session-level scheduling/calendar and trainer rostering
- SMS/phone OTP verification
- Native mobile apps
- Automated marketing campaigns (and no messages to customers during development)

## Success measures

| Metric | Measured by |
|---|---|
| Booking requests per week | `bookings` table |
| Lead → conversion rate | Lead status history |
| Conversion by package / emirate / source | Admin analytics |
| Response time to new leads | `activity_logs` (first CONTACTED timestamp − created) |
| Site performance | Lighthouse ≥ 90 on mobile for Performance, Accessibility, SEO, Best Practices |

## Guiding principles

1. **Truthful marketing.** Use only verified prices, claims, qualifications and customer results. See [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md).
2. **Privacy by default.** Collect only the data we need, record consent, keep no customer data in Git.
3. **Conversion first.** Every page leads to *Book* or *WhatsApp*.
4. **Premium but fast.** Cinematic design within strict performance and accessibility budgets.
5. **Professional engineering.** Small reviewed PRs, CI, tests, documentation.

## Stakeholders

| Role | Responsibility |
|---|---|
| Owner / project approver | Business decisions, PR approval, content verification |
| Engineering (Claude Code) | Architecture, implementation, testing, documentation |
| Trainers (future users) | Work assigned leads in the trainer dashboard |
| Customers | Submit bookings, manage their requests |

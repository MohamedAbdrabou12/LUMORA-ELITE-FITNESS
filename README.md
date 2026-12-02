# LUMORA — Elite Fitness & Lifestyle

> **PERSONAL TRAINING, AT YOUR PLACE.**
> Mobile • Doorstep • Wellness & Personal Training across the United Arab Emirates.

This is the source code and documentation for the Lumora platform. It covers marketing, customer acquisition, booking requests and lead management for a mobile personal-training business: training at home, in residential gyms and at outdoor locations.

> **Status:** backend core and public pages done; booking, customer and admin UIs in progress. See [PROJECT_MASTER.md](PROJECT_MASTER.md).
> See [docs/PROJECT_STATUS.md](docs/PROJECT_STATUS.md) and
> [docs/DEVELOPMENT_ROADMAP.md](docs/DEVELOPMENT_ROADMAP.md).

---

## What the platform will do

| Area | Summary |
|---|---|
| Public website | Cinematic, premium marketing site: Home, About, Programs, Transformations, Contact, Booking |
| Lead generation | Multi-step booking request without an account, with UTM and source tracking, consent capture, duplicate detection and anti-spam |
| Customer accounts | Passwordless email OTP login and a dashboard to track booking requests and the chosen package |
| Admin system | Role-based lead pipeline (NEW → CONTACTED → INTERESTED → BOOKING_REQUESTED → CONVERTED / LOST), notes, activity log, CSV export, statistics |
| AI assistant | Bilingual (Arabic/English) assistant grounded in a verified knowledge base. It guides visitors toward booking or WhatsApp |

## Technology

| Layer | Stack |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS, Motion, React Router, TanStack Query, React Hook Form, Zod |
| Backend | Python, FastAPI, SQLAlchemy 2.x (async), Pydantic v2, Alembic |
| Database | PostgreSQL |
| Infrastructure | Docker, Docker Compose, GitHub Actions |
| Testing | Vitest, Testing Library, Pytest, Playwright |

## Repository layout (target)

```
.
├── frontend/          React + Vite application            (Phase 1)
├── backend/           FastAPI application + Alembic       (Phase 1)
├── infrastructure/    Docker / deployment configuration    (Phase 1, 9)
├── assets/            Approved, non-sensitive design assets
├── reference/         PRIVATE source material (git-ignored)
├── docs/              Requirements, architecture, decisions, reports
├── scripts/           Developer tooling
└── .github/           CI workflows, templates, Dependabot
```

## Getting started

```powershell
pwsh -File scripts\start-local.ps1      # then open http://localhost:5173
pwsh -File scripts\stop-local.ps1
```
Full guide: [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md). Never commit `.env` files.

## Project management (start here)

| File | Purpose |
|---|---|
| [PROJECT_MASTER.md](PROJECT_MASTER.md) | Single source of truth: business, design, architecture, requirements and status |
| [PROJECT_ROADMAP.md](PROJECT_ROADMAP.md) | Phases, priorities, acceptance criteria |
| [TASKS.md](TASKS.md) | Actionable checklist with evidence |
| [DATABASE_STATUS.md](DATABASE_STATUS.md) | Verified database state |
| [GITHUB_ISSUES_AUDIT.md](GITHUB_ISSUES_AUDIT.md) | Every issue, its PR and evidence |
| [MEDIA_ASSETS_CATALOG.md](MEDIA_ASSETS_CATALOG.md) | All media: originals, processed, generated |

## Documentation

Most of these documents arrive with the Phase 0 pull request.

| Document | Purpose |
|---|---|
| [PROJECT_OVERVIEW](docs/PROJECT_OVERVIEW.md) | Business context and goals |
| [REQUIREMENTS](docs/REQUIREMENTS.md) | Functional and non-functional requirements, official packages |
| [ARCHITECTURE](docs/ARCHITECTURE.md) | System architecture |
| [DATABASE_DESIGN](docs/DATABASE_DESIGN.md) | Data model and relationships |
| [API_DESIGN](docs/API_DESIGN.md) | REST API (`/api/v1`) |
| [SECURITY_PLAN](docs/SECURITY_PLAN.md) | Security and privacy controls |
| [ASSET_INVENTORY](docs/ASSET_INVENTORY.md) | Supplied media and how it may be used |
| [OPEN_QUESTIONS](docs/OPEN_QUESTIONS.md) | Business information still needed |
| [DEVELOPMENT_ROADMAP](docs/DEVELOPMENT_ROADMAP.md) | Phases and features |
| [GIT_WORKFLOW](docs/GIT_WORKFLOW.md) | Branching, commits, pull requests |
| [DEVELOPMENT_WORKFLOW](docs/DEVELOPMENT_WORKFLOW.md) | The 12-step feature lifecycle |
| [DECISIONS](docs/DECISIONS.md) | Architecture decision records |

## Contact (public business details)

- WhatsApp: [wa.me/971551612360](https://wa.me/971551612360)
- Phone: [+971 55 161 2360](tel:+971551612360)

## Licence

**No licence has been granted.** The repository is public, but that does not make it open source. All rights are reserved by the owner until a licence is explicitly approved and added.

## Security

Please report vulnerabilities privately. See [SECURITY.md](SECURITY.md).

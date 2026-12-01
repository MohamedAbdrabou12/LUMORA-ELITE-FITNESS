# Development Workflow — Feature Lifecycle

Every feature, fix or change goes through these 12 steps. A feature is **not complete** until steps 1–11 are done and step 12 has been approved.

| # | Step | Output |
|---|---|---|
| 1 | **Plan** | Issue updated with scope, affected frontend/backend modules, tables, API changes, security implications, regression risks and acceptance criteria |
| 2 | **Branch** | `feature/…` (or `fix/…`, etc.) created from the latest `main` |
| 3 | **Implement** | Code that follows the existing architecture and conventions |
| 4 | **Self-review** | Every changed file checked against [CODE_REVIEW_GUIDELINES.md](../CODE_REVIEW_GUIDELINES.md) |
| 5 | **Test** | All relevant checks run locally (see the matrix below) |
| 6 | **Fix** | Every failure fixed. Nothing skipped or hidden |
| 7 | **Regression review** | Existing behaviour confirmed intact; full test suite run |
| 8 | **Document** | Docs, API docs, a changelog fragment in `docs/changes/`, and `FEATURE_TRACKER.md` updated |
| 9 | **Commit & push** | Conventional commits; staged files inspected for secrets |
| 10 | **Pull request** | Template filled in with actual results |
| 11 | **Final review** | Full diff reviewed once more on GitHub |
| 12 | **Merge** | Only after green CI **and** explicit owner approval |

## Test matrix

| Check | Frontend | Backend | When |
|---|---|---|---|
| Lint | ESLint | Ruff | Every PR |
| Types | `tsc --noEmit` | mypy | Every PR |
| Unit tests | Vitest | Pytest | Every PR |
| Integration tests | Testing Library | Pytest + PostgreSQL service | Every PR |
| Migrations | — | `alembic upgrade head` → `downgrade base` → `upgrade head` | Schema changes |
| Build | `vite build` | Docker build | Every PR |
| E2E | Playwright | — | User-journey changes, before releases |
| Security | `npm audit` | `pip-audit` | Every PR, weekly |
| Secrets | Gitleaks | Gitleaks | Every push |
| Responsive / themes | Manual + Playwright viewports | — | UI changes |

## Feature report

After every feature, post this in the PR and in the hand-off message:

```
FEATURE:
Branch:
Business purpose:
Implementation:
Files changed:
Database changes:
API changes:
Security review:
Tests executed:
Test results:
Known issues:
GitHub Pull Request:
Approval required:
```

## Definition of Done

- Acceptance criteria met
- Tests written and passing in CI
- Self-review and final review done
- Documentation updated
- No secrets, customer data or invented business information
- Owner approval recorded on the PR

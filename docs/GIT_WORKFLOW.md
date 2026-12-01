# Git Workflow

## Branch model

`main` is the only long-lived branch. Work happens on short-lived branches that are merged back through reviewed pull requests.

| Branch | Purpose | Example |
|---|---|---|
| `main` | Stable, reviewed, releasable code only | — |
| `feature/*` | New functionality | `feature/email-otp` |
| `fix/*` | Bug fixes | `fix/booking-phone-validation` |
| `refactor/*` | Behaviour-preserving improvements | `refactor/lead-repository` |
| `docs/*` | Documentation only | `docs/phase-0-discovery` |
| `test/*` | Test additions and improvements | `test/otp-expiry` |
| `chore/*` | Tooling, CI, dependencies, infrastructure | `chore/ci-backend` |

Rules:

- Branch from the latest `main`: `git switch main && git pull --ff-only && git switch -c feature/x`.
- Use lowercase kebab-case names that describe the change.
- One feature or fix per branch.
- Never commit directly to `main`. Never force-push to `main`.
- Never delete a branch that contains unmerged work.
- Rebase a feature branch onto `main` before review if it has fallen behind. Force-pushing **your own feature branch** with `--force-with-lease` is fine.

## Commits

[Conventional Commits](https://www.conventionalcommits.org/) format:

```
type(scope): imperative summary under ~72 chars

Optional body explaining *why*, not what.

Refs #123
```

| Type | Use for |
|---|---|
| `feat` | New user-facing capability |
| `fix` | Bug fix |
| `refactor` | Internal change, no behaviour change |
| `docs` | Documentation |
| `test` | Tests only |
| `chore` | Maintenance, dependencies |
| `ci` | GitHub Actions |
| `perf` | Performance |
| `build` | Build system, Docker |

Scopes follow the modules: `auth`, `users`, `leads`, `bookings`, `packages`, `trainers`, `testimonials`, `chat`, `admin`, `analytics`, `notifications`, `ui`, `home`, `seo`, `infra`, `repo`.

**Before every commit:**

```bash
git status
git diff --cached --stat
git diff --cached          # read it
```

Confirm that no `.env`, credentials, customer data or private media are staged.

## Pull requests

- Target `main`.
- Fill in every section of the [PR template](../.github/PULL_REQUEST_TEMPLATE.md) with **real** test output.
- Link the issue: `Closes #N`.
- Required checks must pass.
- The project owner must **explicitly approve** before merge.
- Use **squash merge**, with the PR title in Conventional Commit form.
- Delete the branch after it has been merged.

## Protection on `main`

- Pull request required before merging
- Required status checks must pass
- Force pushes and deletion blocked
- Linear history (squash merges)

## Releases

After Phase 9, production releases are tagged from `main` using SemVer (`v1.0.0`). Deployment to production happens only from a tag and only with the owner's explicit approval.

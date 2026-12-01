# Contributing to Lumora

Lumora is a commercial product developed in a public repository. All work follows the process below.

## Ground rules

1. **Never commit to `main` directly.** Every change goes through a branch and a pull request.
2. **One feature per branch.** Keep pull requests small and independently testable.
3. **Never commit secrets, customer data or private media.** See [SECURITY.md](SECURITY.md).
4. **Never invent business information.** That includes prices, package features, trainer qualifications, policies, discounts, customer results and social links. If something is unknown, add it to [docs/OPEN_QUESTIONS.md](docs/OPEN_QUESTIONS.md) and use a clearly marked placeholder.
5. **Never fake or hide test results.** A failing check gets fixed, not skipped.
6. **Merges need explicit approval from the project owner.**

## Workflow

The complete lifecycle is in [docs/DEVELOPMENT_WORKFLOW.md](docs/DEVELOPMENT_WORKFLOW.md). Branch and commit conventions are in [docs/GIT_WORKFLOW.md](docs/GIT_WORKFLOW.md).

Summary:

```bash
git switch main && git pull --ff-only
git switch -c feature/<short-name>
# implement → self-review → test → fix → document
git add -p                       # stage deliberately, never `git add .` blindly
git diff --cached                # inspect what you are committing
git commit -m "feat(scope): summary"
git push -u origin feature/<short-name>
gh pr create --base main
```

## Commit messages

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <imperative summary>

feat(auth): implement email OTP verification
fix(booking): correct booking validation
docs(api): document authentication endpoints
```

Types: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `ci`, `perf`, `style`, `build`.

## Before opening a pull request

- [ ] Branch is up to date with `main`
- [ ] Lint, type checks, tests and build pass locally
- [ ] Every changed file has been self-reviewed against [CODE_REVIEW_GUIDELINES.md](CODE_REVIEW_GUIDELINES.md)
- [ ] Documentation updated and a changelog fragment added in `docs/changes/` (see its README)
- [ ] No secrets, `.env` files, customer data or private media are staged
- [ ] The PR template is filled in with **actual** test output

## Code style

- **Frontend:** ESLint + Prettier, strict TypeScript, functional components, feature-based folders.
- **Backend:** Ruff (lint + format), type-checked, layered as router → service → repository → model.
- Prefer clarity over cleverness. Avoid new dependencies unless they are justified in the PR.

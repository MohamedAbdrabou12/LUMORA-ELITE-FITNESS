# Code Review Guidelines

Every pull request is reviewed twice: by the author (self-review, step 4 of the [development workflow](docs/DEVELOPMENT_WORKFLOW.md)) and by the reviewer before approval. Use this checklist for both.

## 1. Correctness
- [ ] Meets the acceptance criteria in the linked issue
- [ ] Edge cases handled: empty, null, duplicate, very long input, concurrent requests
- [ ] No behaviour change outside the stated scope

## 2. Business accuracy
- [ ] Prices, package names, sessions and validity match [docs/REQUIREMENTS.md](docs/REQUIREMENTS.md#official-packages) exactly
- [ ] No invented claims: discounts, "free" offers, guarantees, qualifications, results, policies, social URLs
- [ ] Customer stories use only verified, consented content. Placeholders are clearly labelled

## 3. Security & privacy
- [ ] No secrets, tokens, `.env` values or customer data in code, fixtures, logs or screenshots
- [ ] Input validated at the boundary (Zod on the client, Pydantic on the server)
- [ ] Authorization checked server-side on every protected endpoint (ownership + role)
- [ ] No raw SQL string interpolation; ORM or bound parameters only
- [ ] No `dangerouslySetInnerHTML` or unescaped user content
- [ ] OTPs and session tokens are hashed at rest and never logged
- [ ] Rate limits on authentication, lead and chat endpoints
- [ ] Personal data collection is necessary and consent is recorded

## 4. Data & API
- [ ] Schema changes come with an Alembic migration (upgrade **and** downgrade)
- [ ] Indexes exist for new query patterns
- [ ] Writes that must be atomic run in a single transaction
- [ ] API changes are backwards-compatible within `/api/v1`, or versioned
- [ ] Responses follow the standard envelope and error format in [docs/API_DESIGN.md](docs/API_DESIGN.md)

## 5. Quality
- [ ] Clear naming; no dead code, unused imports, `console.log`/`print` debugging, or commented-out blocks
- [ ] No duplicated logic that should be shared
- [ ] No unnecessary dependency or abstraction
- [ ] Errors handled and surfaced with useful, non-leaky messages

## 6. Frontend experience
- [ ] Works on mobile, tablet and desktop
- [ ] Dark **and** light themes both checked
- [ ] Accessible: semantic HTML, labels, focus order, keyboard use, contrast, `prefers-reduced-motion`
- [ ] Images responsive and lazy-loaded; no layout shift
- [ ] Animations are subtle and don't block interaction

## 7. Tests
- [ ] New behaviour has tests; bug fixes have a regression test
- [ ] All CI checks are green, with actual results pasted in the PR
- [ ] No skipped or weakened tests without a documented reason

## Review etiquette
- Comment on the code, not the person.
- Prefix non-blocking remarks with **nit:**.
- Mark blocking problems clearly with **blocking:**.
- The author resolves a thread only after addressing it.

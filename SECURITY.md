# Security Policy

## Reporting a vulnerability

Please **do not open a public issue** for security problems.

Report vulnerabilities privately through GitHub's **"Report a vulnerability"** button (Security → Advisories) in this repository. Include:

- a description of the issue and its impact,
- steps to reproduce,
- affected URLs, endpoints or files, and
- any suggested remediation.

We aim to acknowledge reports within 3 business days.

## Supported versions

Only the latest deployment from `main` is supported.

## What must never be in this repository

This repository is **public**. The following must never be committed, including in Git history:

- `.env` files or any real configuration values
- API keys, SMTP passwords, session/JWT secrets, database credentials
- SSH keys, certificates, access tokens
- OTP codes or authentication logs
- Customer personal information (names, emails, phone numbers, notes)
- Customer photographs or videos without verified written authorization
- Confidential business documents (the `reference/` folder is git-ignored for this reason)

## If a secret is exposed

1. Stop the affected workflow or deployment.
2. Notify the project owner immediately.
3. **Rotate the secret first.** Removing it from Git does not make it safe again.
4. Remove it from history where appropriate (`git filter-repo`), coordinated with the owner.
5. Verify the fix with a fresh secret scan.
6. Record the incident in `docs/DECISIONS.md` (without the secret value).

## Automated protections

- Gitleaks secret scanning runs in CI on every push and pull request.
- GitHub secret scanning and push protection are enabled where available.
- Dependabot monitors dependencies.

The security design is described in [docs/SECURITY_PLAN.md](docs/SECURITY_PLAN.md).

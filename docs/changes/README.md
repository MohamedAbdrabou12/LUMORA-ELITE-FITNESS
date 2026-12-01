# Changelog fragments

Each pull request adds **one file** here instead of editing `docs/CHANGELOG.md`. Parallel PRs then never conflict on the same lines.

- **Name:** `<issue-number>-<short-slug>.md`, e.g. `13-customer-api.md`
- **Content:** one or more Keep-a-Changelog bullets under a heading (`### Added`, `### Changed`, `### Fixed`, `### Security`)

```markdown
### Added
- Customer API (#13): `/me`, `/me/bookings`, consent preferences.
```

At release time, the fragments are folded into `docs/CHANGELOG.md` under the new version, and the fragment files are deleted in the same PR.

### Added
- Public website (#21, #22, #23, #26): bilingual English/Arabic (RTL) with typed dictionaries and a parity test; Home (12 sections incl. hero video with graceful fallback, packages, transformations, how it works, FAQ, final CTA), About, Programs (live package data from the API, comparison table, select → booking), Transformations (approved client media, no names, durations or numbers), Contact (WhatsApp/phone). All public pages pre-rendered. Copy uses verified facts only; a unit test bans unverified claims.
### Fixed
- E2E now serves the build like production static hosting (`tests/e2e/serve.mjs`). `vite preview` served the root HTML for `/about`, causing hydration mismatches.

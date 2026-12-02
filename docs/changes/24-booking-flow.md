### Added
- Multi-step bilingual booking request form at `/booking` (#24): client-side validation mirroring the API, `?package=` pre-selection, opt-in-only marketing consent, honeypot and form-timing fields, idempotency key, server field errors mapped back to their step, rate-limit guidance and a success card that states the request is not yet confirmed.

### Fixed
- Step "Continue" and "Send request" buttons are keyed separately so React does not reuse the same element and submit the form from step 2.

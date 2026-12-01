### Added
- Frontend API layer (#79): typed clients for packages, bookings, auth and `/me`; automatic `X-CSRF-Token` on mutations; booking form Zod schema mirroring the backend rules (shared test cases); session-scoped first-touch UTM/referrer/landing-page capture that never throws.

### Added
- Customer API (#13): `GET/PATCH /api/v1/me`, `GET /me/bookings` (own requests only: linked account or verified email, never by phone), `GET/PUT /me/consents` (opt-out appended to the consent ledger). CSRF required on mutations; profile audit records field names only.

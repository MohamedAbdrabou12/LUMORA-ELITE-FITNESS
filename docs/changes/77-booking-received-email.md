### Added
- "Request received" email after each new booking request (#77, FR-LEAD-09): sent in the background, never on idempotent replays or duplicates, states that the booking is not confirmed until the team makes contact; provider failures are logged without personal data and never affect the stored request.

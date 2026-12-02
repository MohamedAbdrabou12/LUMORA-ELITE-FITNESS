### Added
- Contact form on `/contact` (EN/AR) and `POST /api/v1/contact` (#27). A message creates or reuses the lead (source `contact_form`), is stored in the new `contact_messages` table, records opt-in consent and audits `contact.created` without copying the message body. It uses the same honeypot, fill-time and per-IP/per-email rate limits as bookings; an identical message re-sent within minutes is not stored twice.
- Migration `0003_contact_messages` (additive: one table, three indexes).

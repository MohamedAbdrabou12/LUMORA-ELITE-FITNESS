/**
 * Contact form validation. Mirrors backend/app/modules/contact/schemas.py; the backend
 * re-validates everything and remains the authority.
 */
import { z } from "zod";

import type { Attribution } from "~/features/attribution/attribution";
import { bookingSchema } from "~/features/booking/schema";

// Same identity and consent rules as a booking request, so one lead record fits both.
const base = bookingSchema;

export const contactSchema = z.object({
  full_name: base.shape.full_name,
  email: base.shape.email,
  phone: base.shape.phone,
  message: z
    .string()
    .trim()
    .min(10, "Please write at least 10 characters.")
    .max(2000, "Please keep your message under 2000 characters."),
  marketing_consent: base.shape.marketing_consent,
  website: base.shape.website,
});

export type ContactForm = z.input<typeof contactSchema>;
export type ContactValues = z.output<typeof contactSchema>;

export function toContactPayload(
  values: ContactValues,
  formStartedAt: number,
  attribution: Attribution | null,
): Record<string, unknown> {
  return { ...values, form_started_at: formStartedAt, attribution: attribution ?? {} };
}

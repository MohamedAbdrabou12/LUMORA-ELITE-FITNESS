/**
 * Booking form validation. Mirrors backend/app/modules/bookings/schemas.py so users get
 * instant feedback; the backend remains the authority (it re-validates everything).
 */
import { z } from "zod";

import type { Attribution } from "~/features/attribution/attribution";

export const EMIRATES = [
  "dubai",
  "abu_dhabi",
  "sharjah",
  "ajman",
  "ras_al_khaimah",
  "fujairah",
  "umm_al_quwain",
] as const;
export const FITNESS_GOALS = [
  "weight_loss",
  "strength",
  "mobility",
  "general_fitness",
  "other",
] as const;
export const LOCATION_TYPES = ["home", "residential_gym", "outdoor", "undecided"] as const;
export const DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"] as const;
export const TIME_WINDOWS = ["early_morning", "morning", "afternoon", "evening"] as const;

// UAE mobile in local form (05X XXX XXXX) or any international number with a country code.
const PHONE = /^(?:0?5\d(?:[\s-]?\d){7}|\+[1-9](?:[\s-]?\d){6,14})$/;

export const bookingSchema = z
  .object({
    full_name: z
      .string()
      .trim()
      .min(2, "Enter your full name.")
      .max(120, "Name is too long.")
      .refine((v) => /\p{L}/u.test(v), "Enter your full name."),
    email: z.email("Enter a valid email address.").max(254),
    phone: z
      .string()
      .trim()
      .regex(PHONE, "Enter a valid phone number, including the country code."),
    country: z
      .string()
      .regex(/^[A-Z]{2}$/)
      .default("AE"),
    emirate: z.enum(EMIRATES).optional(),
    area: z.string().trim().max(120).optional(),
    location_type: z.enum(LOCATION_TYPES).default("undecided"),
    fitness_goal: z.enum(FITNESS_GOALS, { error: "Choose a goal." }),
    package_code: z
      .string()
      .regex(/^[a-z0-9-]{1,32}$/)
      .optional(),
    preferred_schedule: z
      .object({
        days: z.array(z.enum(DAYS)).max(7).default([]),
        time_windows: z.array(z.enum(TIME_WINDOWS)).max(4).default([]),
      })
      .default({ days: [], time_windows: [] }),
    notes: z.string().max(1000, "Please keep notes under 1000 characters.").optional(),
    // Opt-in only: nothing is pre-ticked (SECURITY_PLAN §3).
    marketing_consent: z
      .object({ email: z.boolean(), whatsapp: z.boolean(), phone: z.boolean() })
      .default({ email: false, whatsapp: false, phone: false }),
    website: z.string().max(200).default(""), // honeypot: humans leave it empty
  })
  .refine((v) => v.country !== "AE" || v.emirate !== undefined, {
    path: ["emirate"],
    message: "Select your emirate.",
    // Report alongside other field errors instead of only after they're fixed.
    when: () => true,
  });

export type BookingForm = z.input<typeof bookingSchema>;
export type BookingValues = z.output<typeof bookingSchema>;

/** Build the API payload. Empty optional strings are omitted rather than sent blank. */
export function toBookingPayload(
  values: BookingValues,
  formStartedAt: number,
  attribution: Attribution | null,
): Record<string, unknown> {
  const blankToUndefined = (v: string | undefined) => (v && v.trim() ? v.trim() : undefined);
  return {
    ...values,
    area: blankToUndefined(values.area),
    notes: blankToUndefined(values.notes),
    form_started_at: formStartedAt,
    attribution: attribution ?? {},
  };
}

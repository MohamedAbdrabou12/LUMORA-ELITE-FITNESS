/**
 * Typed clients for /api/v1. Shapes mirror the backend Pydantic schemas
 * (docs/API_DESIGN.md). Prices are integer minor units; never do float maths on them.
 */
import { apiRequest, postJson, sendJson } from "./api";

export interface Money {
  amount_minor: number;
  currency: string;
  formatted: string;
}

export interface TrainingPackage {
  code: string;
  name: string;
  tier_label: string;
  sessions: number;
  validity_days: number;
  price: Money;
  price_per_session: Money;
  ideal_for: string;
  is_most_popular: boolean;
  features: string[];
}

export interface BookingCreated {
  reference: string;
  status: "submitted";
  message: string;
}

export interface User {
  id: string;
  full_name: string;
  email: string;
  phone: string | null;
  roles: string[];
}

export interface MyBooking {
  reference: string;
  status: "submitted" | "in_review" | "confirmed" | "cancelled";
  created_at: string;
  package: { code: string; name: string; tier_label: string } | null;
  fitness_goal: string;
  training_location_type: string;
  emirate: string | null;
  area: string | null;
  preferred_schedule: { days?: string[]; time_windows?: string[] };
}

export interface ConsentPreferences {
  email: boolean;
  whatsapp: boolean;
  phone: boolean;
}

export type OtpPurpose = "login" | "signup";

export const packagesApi = {
  list: async () => (await apiRequest<TrainingPackage[]>("/packages")).data,
  get: async (code: string) =>
    (await apiRequest<TrainingPackage>(`/packages/${encodeURIComponent(code)}`)).data,
};

export const bookingsApi = {
  create: async (payload: unknown, idempotencyKey: string) =>
    (
      await postJson<BookingCreated>("/bookings", payload, {
        headers: { "Idempotency-Key": idempotencyKey },
      })
    ).data,
};

export interface ContactReceived {
  received: boolean;
  message: string;
}

export const contactApi = {
  send: async (payload: unknown) => (await postJson<ContactReceived>("/contact", payload)).data,
};

export const authApi = {
  requestCode: async (email: string, purpose: OtpPurpose) =>
    (await postJson<{ message: string }>("/auth/otp/request", { email, purpose })).data,
  verify: async (payload: {
    email: string;
    code: string;
    purpose: OtpPurpose;
    full_name?: string;
    phone?: string;
  }) => (await postJson<User>("/auth/otp/verify", payload)).data,
  session: async () => (await apiRequest<User>("/auth/session")).data,
  logout: async () => {
    await apiRequest<null>("/auth/logout", { method: "POST" });
  },
};

export const meApi = {
  profile: async () => (await apiRequest<User>("/me")).data,
  update: async (changes: { full_name?: string; phone?: string }) =>
    (await sendJson<User>("PATCH", "/me", changes)).data,
  bookings: async () => (await apiRequest<MyBooking[]>("/me/bookings")).data,
  consents: async () => (await apiRequest<ConsentPreferences>("/me/consents")).data,
  updateConsents: async (prefs: ConsentPreferences) =>
    (await sendJson<ConsentPreferences>("PUT", "/me/consents", prefs)).data,
};

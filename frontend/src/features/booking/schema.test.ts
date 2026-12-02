import { describe, expect, it } from "vitest";

import { bookingSchema, toBookingPayload } from "./schema";

const valid = {
  full_name: "Sara Ahmed",
  email: "sara@example.com",
  phone: "050 123 4567",
  emirate: "dubai",
  fitness_goal: "strength",
  package_code: "gold",
};

describe("bookingSchema", () => {
  it("accepts a valid UAE request and applies safe defaults", () => {
    const result = bookingSchema.parse(valid);
    expect(result.country).toBe("AE");
    expect(result.location_type).toBe("undecided");
    expect(result.marketing_consent).toEqual({ email: false, whatsapp: false, phone: false });
    expect(result.website).toBe("");
  });

  it("reports a missing emirate together with other field errors", () => {
    const result = bookingSchema.safeParse({ full_name: "", email: "x", phone: "1" });
    const fields = result.error?.issues.map((i) => i.path[0]);
    expect(fields).toContain("emirate");
    expect(fields).toContain("full_name");
  });

  it("accepts international numbers and no emirate outside the UAE", () => {
    const result = bookingSchema.safeParse({
      ...valid,
      country: "GB",
      emirate: undefined,
      phone: "+44 20 7946 0958",
    });
    expect(result.success).toBe(true);
  });

  // Same cases as backend/app/tests/test_bookings_validation.py
  it.each([
    [{ phone: "12345" }, "phone"],
    [{ email: "not-an-email" }, "email"],
    [{ full_name: "12345" }, "full_name"],
    [{ emirate: undefined }, "emirate"],
    [{ emirate: "doha" }, "emirate"],
    [{ fitness_goal: "lose 10kg in a week" }, "fitness_goal"],
    [{ notes: "x".repeat(1001) }, "notes"],
    [{ package_code: "GOLD!" }, "package_code"],
  ])("rejects %o on %s", (override, field) => {
    const result = bookingSchema.safeParse({ ...valid, ...override });
    expect(result.success).toBe(false);
    expect(result.error?.issues.map((i) => i.path[0])).toContain(field);
  });
});

describe("toBookingPayload", () => {
  it("drops blank optional text and attaches timing and attribution", () => {
    const values = bookingSchema.parse({ ...valid, area: "  ", notes: "" });
    const payload = toBookingPayload(values, 1234, { utm_source: "instagram" });
    expect(payload.area).toBeUndefined();
    expect(payload.notes).toBeUndefined();
    expect(payload.form_started_at).toBe(1234);
    expect(payload.attribution).toEqual({ utm_source: "instagram" });
  });
});

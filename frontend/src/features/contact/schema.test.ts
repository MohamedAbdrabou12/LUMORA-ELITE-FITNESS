import { describe, expect, it } from "vitest";

import { contactSchema, toContactPayload } from "./schema";

const valid = {
  full_name: "Sara Ahmed",
  email: "sara@example.com",
  phone: "050 123 4567",
  message: "Do you train clients in Dubai Marina?",
};

describe("contactSchema", () => {
  it("accepts a valid message with consent off by default", () => {
    const parsed = contactSchema.parse(valid);
    expect(parsed.marketing_consent).toEqual({ email: false, whatsapp: false, phone: false });
    expect(parsed.website).toBe("");
  });

  it.each([
    [{ message: "too short" }, "message"],
    [{ message: "x".repeat(2001) }, "message"],
    [{ email: "nope" }, "email"],
    [{ phone: "123" }, "phone"],
    [{ full_name: "12345" }, "full_name"],
  ])("rejects %j", (override, field) => {
    const result = contactSchema.safeParse({ ...valid, ...override });
    expect(result.success).toBe(false);
    expect(result.error?.issues.map((i) => i.path[0])).toContain(field);
  });

  it("trims the message and adds timing and attribution to the payload", () => {
    const values = contactSchema.parse({ ...valid, message: "  Hello, is Sharjah covered?  " });
    const payload = toContactPayload(values, 123, null);
    expect(payload).toMatchObject({
      message: "Hello, is Sharjah covered?",
      form_started_at: 123,
      attribution: {},
    });
  });
});

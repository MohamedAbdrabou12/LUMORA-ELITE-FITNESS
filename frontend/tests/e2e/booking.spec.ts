import { type Page, type Route, expect, test } from "@playwright/test";

const PACKAGES = {
  data: [
    {
      code: "gold",
      name: "Gold",
      tier_label: "Transform",
      sessions: 24,
      validity_days: 120,
      price: { amount_minor: 360000, currency: "AED", formatted: "AED 3,600" },
      price_per_session: { amount_minor: 15000, currency: "AED", formatted: "AED 150" },
      ideal_for: "",
      is_most_popular: true,
      features: [],
    },
  ],
  meta: { request_id: null },
};

async function mockPackages(page: Page) {
  await page.route("**/api/v1/packages", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(PACKAGES) }),
  );
}

async function fillStepOne(page: Page, phone = "050 123 4567") {
  await page.getByLabel("Full name").fill("Sara Ahmed");
  await page.getByRole("textbox", { name: "Email" }).fill("sara@example.com");
  await page.getByLabel("Phone (WhatsApp preferred)").fill(phone);
  await page.getByLabel("Emirate").selectOption("dubai");
  await page.getByRole("button", { name: "Continue" }).click();
}

async function fillStepTwo(page: Page) {
  await page.getByText("At home").click();
  await page.getByLabel("Main goal").selectOption("strength");
  await page.getByText("Mon", { exact: true }).click();
  await page.getByText("Morning", { exact: true }).click();
  await page.getByRole("button", { name: "Continue" }).click();
}

test("completes a booking request and shows the reference without claiming confirmation", async ({
  page,
}) => {
  await mockPackages(page);
  let body: Record<string, unknown> = {};
  let idempotencyKey = "";
  await page.route("**/api/v1/bookings", async (route: Route) => {
    body = route.request().postDataJSON();
    idempotencyKey = route.request().headers()["idempotency-key"] ?? "";
    await route.fulfill({
      status: 201,
      contentType: "application/json",
      body: JSON.stringify({
        data: { reference: "LUM-ABC234", status: "submitted", message: "" },
        meta: {},
      }),
    });
  });

  await page.goto("/booking?package=gold");
  await fillStepOne(page);
  await fillStepTwo(page);
  await page.getByRole("checkbox", { name: "WhatsApp" }).check();
  await page.getByRole("button", { name: "Send request" }).click();

  await expect(page.getByRole("heading", { name: "Request received" })).toBeVisible();
  await expect(page.getByText("LUM-ABC234").first()).toBeVisible();
  await expect(page.getByText(/not confirmed until we contact you/)).toBeVisible();

  expect(body).toMatchObject({
    full_name: "Sara Ahmed",
    email: "sara@example.com",
    phone: "050 123 4567",
    country: "AE",
    emirate: "dubai",
    location_type: "home",
    fitness_goal: "strength",
    package_code: "gold", // pre-selected from ?package=gold
    preferred_schedule: { days: ["mon"], time_windows: ["morning"] },
    marketing_consent: { email: false, whatsapp: true, phone: false }, // opt-in only
    website: "", // honeypot untouched
  });
  expect(typeof body.form_started_at).toBe("number");
  expect(idempotencyKey.length).toBeGreaterThanOrEqual(8);
});

test("blocks moving on until the step is valid", async ({ page }) => {
  await mockPackages(page);
  await page.goto("/booking");
  await page.getByRole("button", { name: "Continue" }).click();
  await expect(page.getByText("Enter your full name.")).toBeVisible();
  await expect(page.getByLabel("Full name")).toHaveAttribute("aria-invalid", "true");
  await expect(page.getByText("Select your emirate.")).toBeVisible();
});

test("maps a server field error back to its step", async ({ page }) => {
  await mockPackages(page);
  await page.route("**/api/v1/bookings", (route) =>
    route.fulfill({
      status: 422,
      contentType: "application/json",
      body: JSON.stringify({
        error: {
          code: "VALIDATION_ERROR",
          message: "Some fields are invalid.",
          details: [
            { field: "phone", message: "Enter a valid phone number, including the country code." },
          ],
        },
        meta: { request_id: "r1" },
      }),
    }),
  );
  await page.goto("/booking");
  await fillStepOne(page, "+971 50 000 0000");
  await fillStepTwo(page);
  await page.getByRole("button", { name: "Send request" }).click();
  await expect(page.getByText("Please check the highlighted fields.")).toBeVisible();
  await expect(page.getByLabel("Phone (WhatsApp preferred)")).toBeVisible(); // back on step 1
  await expect(
    page.getByText("Enter a valid phone number, including the country code."),
  ).toBeVisible();
});

test("explains rate limiting and offers WhatsApp", async ({ page }) => {
  await mockPackages(page);
  await page.route("**/api/v1/bookings", (route) =>
    route.fulfill({
      status: 429,
      headers: { "Retry-After": "600" },
      contentType: "application/json",
      body: JSON.stringify({ error: { code: "RATE_LIMITED", message: "", details: [] }, meta: {} }),
    }),
  );
  await page.goto("/booking");
  await fillStepOne(page);
  await fillStepTwo(page);
  await page.getByRole("button", { name: "Send request" }).click();
  await expect(page.getByText(/You've sent several requests recently/)).toBeVisible();
});

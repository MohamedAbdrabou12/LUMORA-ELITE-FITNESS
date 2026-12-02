import { type Page, expect, test } from "@playwright/test";

async function fillForm(page: Page) {
  const form = page.locator("form");
  await form.getByLabel("Full name").fill("Sara Ahmed");
  await form.getByRole("textbox", { name: "Email" }).fill("sara@example.com");
  await form.getByLabel("Phone (WhatsApp preferred)").fill("050 123 4567");
  await form.getByLabel("Your message").fill("Do you train clients in Dubai Marina?");
}

test("sends a contact message with opt-in consent only", async ({ page }) => {
  let body: Record<string, unknown> = {};
  await page.route("**/api/v1/contact", async (route) => {
    body = route.request().postDataJSON();
    await route.fulfill({
      status: 201,
      contentType: "application/json",
      body: JSON.stringify({ data: { received: true, message: "" }, meta: {} }),
    });
  });

  await page.goto("/contact");
  await fillForm(page);
  await page.getByRole("checkbox", { name: "Email" }).check();
  await page.getByRole("button", { name: "Send message" }).click();

  await expect(page.getByRole("heading", { name: "Message received" })).toBeVisible();
  expect(body).toMatchObject({
    full_name: "Sara Ahmed",
    email: "sara@example.com",
    phone: "050 123 4567",
    message: "Do you train clients in Dubai Marina?",
    marketing_consent: { email: true, whatsapp: false, phone: false },
    website: "",
  });
  expect(typeof body.form_started_at).toBe("number");
});

test("shows validation errors before sending", async ({ page }) => {
  let called = false;
  await page.route("**/api/v1/contact", (route) => {
    called = true;
    return route.abort();
  });
  await page.goto("/contact");
  await page.getByLabel("Your message").fill("short");
  await page.getByRole("button", { name: "Send message" }).click();
  await expect(page.getByText("Enter your full name.")).toBeVisible();
  await expect(page.getByText("Please write at least 10 characters.")).toBeVisible();
  expect(called).toBe(false);
});

test("shows a server field error on the matching field", async ({ page }) => {
  await page.route("**/api/v1/contact", (route) =>
    route.fulfill({
      status: 422,
      contentType: "application/json",
      body: JSON.stringify({
        error: {
          code: "VALIDATION_ERROR",
          message: "Some fields are invalid.",
          details: [{ field: "email", message: "This email domain cannot receive mail." }],
        },
        meta: {},
      }),
    }),
  );
  await page.goto("/contact");
  await fillForm(page);
  await page.getByRole("button", { name: "Send message" }).click();
  await expect(page.getByText("Please check the highlighted fields.")).toBeVisible();
  await expect(page.getByText("This email domain cannot receive mail.")).toBeVisible();
  await expect(page.getByRole("textbox", { name: "Email" })).toHaveAttribute(
    "aria-invalid",
    "true",
  );
});

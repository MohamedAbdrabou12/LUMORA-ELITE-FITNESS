import { expect, test } from "@playwright/test";

const PAGES = [
  ["/", "Personal training, at your place."],
  ["/about", "Elite fitness & lifestyle, at your place"],
  ["/programs", "Choose your strength"],
  ["/transformations", "Transformations"],
  ["/contact", "Talk to us"],
] as const;

for (const [path, heading] of PAGES) {
  test(`${path} renders its heading with no page errors and no horizontal overflow`, async ({
    page,
  }) => {
    const errors: string[] = [];
    page.on("pageerror", (err) => errors.push(err.message));
    await page.goto(path);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(heading);
    const overflow = await page.evaluate(
      () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
    );
    expect(overflow).toBeLessThanOrEqual(0);
    expect(errors).toEqual([]);
  });
}

test("public pages are pre-rendered (content present without JavaScript)", async ({ browser }) => {
  const context = await browser.newContext({ javaScriptEnabled: false });
  const page = await context.newPage();
  for (const [path, heading] of PAGES) {
    await page.goto(path);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(heading);
  }
  await context.close();
});

test("programs page shows a retry state when the API is unavailable", async ({ page }) => {
  await page.route("**/api/v1/packages", (route) => route.fulfill({ status: 503, body: "{}" }));
  await page.goto("/programs");
  await expect(page.getByRole("button", { name: "Try again" })).toBeVisible();
});

test("programs page renders package cards from the API", async ({ page }) => {
  await page.route("**/api/v1/packages", (route) =>
    route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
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
            features: ["Progress Tracking"],
          },
        ],
        meta: { request_id: null },
      }),
    }),
  );
  await page.goto("/programs");
  await expect(page.getByText("AED 3,600").first()).toBeVisible();
  await expect(page.getByText("Most Popular")).toBeVisible();
  await expect(page.getByRole("link", { name: "Choose Gold" })).toHaveAttribute(
    "href",
    "/booking?package=gold",
  );
});

test("Arabic switches the page to right-to-left", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto("/");
  await page.getByRole("button", { name: "Switch to Arabic" }).click();
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await expect(page.locator("html")).toHaveAttribute("lang", "ar");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("تدريب شخصي، في مكانك.");
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
});

import { expect, test } from "@playwright/test";

test.describe("foundation home page", () => {
  test("renders brand and has no console errors", async ({ page }) => {
    const errors: string[] = [];
    page.on("console", (msg) => {
      // The API is not running in this suite; ignore the expected failed health request.
      if (msg.type() === "error" && !msg.text().includes("Failed to load resource")) {
        errors.push(msg.text());
      }
    });
    page.on("pageerror", (err) => errors.push(err.message));

    await page.goto("/");

    await expect(page).toHaveTitle(/Lumora/);
    await expect(page.getByRole("heading", { level: 1 })).toContainText("LUMORA");
    await expect(page.getByRole("status")).toBeVisible();
    expect(errors).toEqual([]);
  });

  test("is pre-rendered (content present without JavaScript)", async ({ browser }) => {
    const context = await browser.newContext({ javaScriptEnabled: false });
    const page = await context.newPage();
    await page.goto("/");
    await expect(page.getByRole("heading", { level: 1 })).toContainText("LUMORA");
    await context.close();
  });

  test("has no horizontal overflow", async ({ page }) => {
    await page.goto("/");
    const overflow = await page.evaluate(
      () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
    );
    expect(overflow).toBeLessThanOrEqual(0);
  });
});

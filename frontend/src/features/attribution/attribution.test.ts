import { describe, expect, it } from "vitest";

import { captureAttribution, parseAttribution, readAttribution } from "./attribution";

function memoryStorage() {
  const data = new Map<string, string>();
  return {
    getItem: (k: string) => data.get(k) ?? null,
    setItem: (k: string, v: string) => void data.set(k, v),
  };
}

describe("attribution", () => {
  it("parses UTM tags, external referrer and landing page", () => {
    const result = parseAttribution(
      new URL("https://lumora.example/programs?utm_source=instagram&utm_campaign=dec"),
      "https://www.google.com/search?q=pt",
    );
    expect(result).toEqual({
      utm_source: "instagram",
      utm_campaign: "dec",
      referrer: "https://www.google.com/search",
      landing_page: "/programs",
    });
  });

  it("ignores internal referrers and clips long values", () => {
    const long = "x".repeat(500);
    const result = parseAttribution(
      new URL(`https://lumora.example/?utm_source=${long}`),
      "https://lumora.example/about",
    );
    expect(result.referrer).toBeUndefined();
    expect(result.utm_source).toHaveLength(200);
  });

  it("keeps the first touch for the rest of the session", () => {
    const storage = memoryStorage();
    captureAttribution(new URL("https://lumora.example/?utm_source=tiktok"), "", storage);
    const second = captureAttribution(
      new URL("https://lumora.example/booking?utm_source=google"),
      "",
      storage,
    );
    expect(second.utm_source).toBe("tiktok");
    expect(readAttribution(storage)?.landing_page).toBe("/");
  });

  it("never throws when storage is unavailable or broken", () => {
    const broken = {
      getItem: () => {
        throw new Error("blocked");
      },
      setItem: () => {
        throw new Error("blocked");
      },
    };
    expect(() =>
      captureAttribution(new URL("https://lumora.example/?utm_source=x"), "", broken),
    ).not.toThrow();
    expect(captureAttribution(new URL("https://lumora.example/"), "", null).landing_page).toBe("/");
  });
});

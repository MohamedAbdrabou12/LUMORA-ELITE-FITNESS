import { describe, expect, it } from "vitest";

import { ar } from "./ar";
import { en } from "./en";
import { fmt } from "./index";
import { featureLabel } from "./packageFeatures";

function shape(value: unknown): unknown {
  if (Array.isArray(value)) return value.map(shape);
  if (value && typeof value === "object") {
    return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, shape(v)]));
  }
  return typeof value;
}

describe("i18n dictionaries", () => {
  it("Arabic has exactly the same keys and list lengths as English", () => {
    expect(shape(ar)).toEqual(shape(en));
  });

  it("no Arabic string is left empty", () => {
    const empty: string[] = [];
    const walk = (v: unknown, path: string) => {
      if (typeof v === "string" && !v.trim()) empty.push(path);
      else if (v && typeof v === "object")
        Object.entries(v).forEach(([k, c]) => walk(c, `${path}.${k}`));
    };
    walk(ar, "ar");
    expect(empty).toEqual([]);
  });

  it("formats placeholders", () => {
    expect(fmt("Choose {name}", { name: "Gold" })).toBe("Choose Gold");
    expect(fmt("Client {n}", { n: 3 })).toBe("Client 3");
    expect(fmt("Hi {missing}", {})).toBe("Hi {missing}");
  });

  it("translates brochure features and falls back to English for unknown labels", () => {
    expect(featureLabel("Session Freeze Option", "ar")).toBe("خيار تجميد الجلسات");
    expect(featureLabel("Session Freeze Option", "en")).toBe("Session Freeze Option");
    expect(featureLabel("New admin-added feature", "ar")).toBe("New admin-added feature");
  });

  it("never states unverified claims", () => {
    const text = JSON.stringify([en, ar]).toLowerCase();
    for (const banned of ["certified", "free consultation", "guarantee", "vat", "refund"]) {
      expect(text).not.toContain(banned);
    }
  });
});

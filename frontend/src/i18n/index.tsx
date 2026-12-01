/**
 * Minimal, dependency-free i18n. `<html lang dir>` is the single source of truth (set before
 * paint by /theme-init.js from the saved choice). English is pre-rendered; Arabic switches on
 * the client and renders right-to-left.
 */
import { useCallback, useSyncExternalStore } from "react";

import { ar } from "./ar";
import { type Dictionary, en } from "./en";

export type Locale = "en" | "ar";
const KEY = "lumora:lang";
const DICTS: Record<Locale, Dictionary> = { en, ar };

function getSnapshot(): Locale {
  return document.documentElement.lang === "ar" ? "ar" : "en";
}
function getServerSnapshot(): Locale {
  return "en";
}
function subscribe(onChange: () => void): () => void {
  const observer = new MutationObserver(onChange);
  observer.observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
  return () => observer.disconnect();
}

export function applyLocale(locale: Locale): void {
  const root = document.documentElement;
  root.lang = locale;
  root.dir = locale === "ar" ? "rtl" : "ltr";
  try {
    window.localStorage.setItem(KEY, locale);
  } catch {
    /* storage blocked: applies for this page view only */
  }
}

export function useLocale(): [Locale, (next: Locale) => void] {
  const locale = useSyncExternalStore(subscribe, getSnapshot, getServerSnapshot);
  const set = useCallback((next: Locale) => applyLocale(next), []);
  return [locale, set];
}

/** Returns the dictionary for the active locale plus a `{placeholder}` formatter. */
export function useT(): {
  t: Dictionary;
  locale: Locale;
  fmt: (s: string, vars: Record<string, string | number>) => string;
} {
  const [locale] = useLocale();
  return { t: DICTS[locale], locale, fmt };
}

export function fmt(template: string, vars: Record<string, string | number>): string {
  return template.replace(/\{(\w+)\}/g, (_, k: string) => String(vars[k] ?? `{${k}}`));
}

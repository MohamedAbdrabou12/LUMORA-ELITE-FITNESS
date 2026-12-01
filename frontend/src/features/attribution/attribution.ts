/**
 * First-touch marketing attribution (FR-LEAD-07). Captured once per browser session and
 * sent with the booking request. No cookies, no third-party tracking.
 */

export interface Attribution {
  utm_source?: string;
  utm_medium?: string;
  utm_campaign?: string;
  utm_term?: string;
  utm_content?: string;
  referrer?: string;
  landing_page?: string;
}

const KEY = "lumora:attribution";
const UTM_KEYS = ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"] as const;
const MAX_LEN = 200;

type StorageLike = Pick<Storage, "getItem" | "setItem">;

function safeStorage(): StorageLike | null {
  try {
    return globalThis.sessionStorage ?? null;
  } catch {
    return null; // blocked storage (privacy mode, iframes)
  }
}

function clip(value: string, max = MAX_LEN): string {
  return value.trim().slice(0, max);
}

export function parseAttribution(url: URL, referrer: string): Attribution {
  const result: Attribution = {};
  for (const key of UTM_KEYS) {
    const value = url.searchParams.get(key);
    if (value) result[key] = clip(value);
  }
  // Only record external referrers; internal navigation is not a source.
  if (referrer) {
    try {
      const ref = new URL(referrer);
      if (ref.host !== url.host) result.referrer = clip(ref.origin + ref.pathname, 2048);
    } catch {
      /* ignore malformed referrers */
    }
  }
  result.landing_page = clip(url.pathname, 2048);
  return result;
}

/** Store first-touch data if none exists yet in this session. Never throws. */
export function captureAttribution(
  url: URL,
  referrer: string,
  storage: StorageLike | null = safeStorage(),
): Attribution {
  const existing = readAttribution(storage);
  if (existing) return existing;
  const fresh = parseAttribution(url, referrer);
  try {
    storage?.setItem(KEY, JSON.stringify(fresh));
  } catch {
    /* quota or blocked storage: attribution is best-effort */
  }
  return fresh;
}

export function readAttribution(storage: StorageLike | null = safeStorage()): Attribution | null {
  try {
    const raw = storage?.getItem(KEY);
    if (!raw) return null;
    const parsed: unknown = JSON.parse(raw);
    return parsed && typeof parsed === "object" ? (parsed as Attribution) : null;
  } catch {
    return null;
  }
}

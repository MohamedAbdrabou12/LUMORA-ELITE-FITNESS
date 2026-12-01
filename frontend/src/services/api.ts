/**
 * Thin, typed client for the Lumora API (`/api/v1`).
 * All responses use the envelope documented in docs/API_DESIGN.md.
 */

export const API_BASE_URL: string = import.meta.env.VITE_API_BASE_URL ?? "/api/v1";

const SAFE_METHODS = new Set(["GET", "HEAD", "OPTIONS"]);
export const CSRF_COOKIE = "lumora_csrf";

export function readCookie(
  name: string,
  source: string = globalThis.document?.cookie ?? "",
): string | null {
  for (const part of source.split(";")) {
    const [key, ...rest] = part.trim().split("=");
    if (key === name) return decodeURIComponent(rest.join("="));
  }
  return null;
}

/** JSON helpers so callers never forget the body encoding. */
export function postJson<T>(
  path: string,
  body: unknown,
  init: RequestInit = {},
): Promise<ApiEnvelope<T>> {
  return apiRequest<T>(path, { ...init, method: "POST", body: JSON.stringify(body) });
}

export function sendJson<T>(
  method: "PUT" | "PATCH",
  path: string,
  body: unknown,
): Promise<ApiEnvelope<T>> {
  return apiRequest<T>(path, { method, body: JSON.stringify(body) });
}

export interface ApiErrorDetail {
  field: string;
  message: string;
}

export interface ApiEnvelope<T> {
  data: T;
  meta: { request_id: string | null } & Record<string, unknown>;
}

interface ApiErrorBody {
  error: { code: string; message: string; details: ApiErrorDetail[] };
  meta: { request_id: string | null };
}

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly details: ApiErrorDetail[];
  readonly requestId: string | null;

  constructor(
    status: number,
    code: string,
    message: string,
    details: ApiErrorDetail[] = [],
    requestId: string | null = null,
  ) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.details = details;
    this.requestId = requestId;
  }
}

function isErrorBody(value: unknown): value is ApiErrorBody {
  return (
    typeof value === "object" &&
    value !== null &&
    "error" in value &&
    typeof (value as ApiErrorBody).error?.code === "string"
  );
}

export async function apiRequest<T>(
  path: string,
  init: RequestInit = {},
  fetchImpl: typeof fetch = fetch,
): Promise<ApiEnvelope<T>> {
  const method = (init.method ?? "GET").toUpperCase();
  const headers: Record<string, string> = {
    Accept: "application/json",
    ...(init.body !== undefined ? { "Content-Type": "application/json" } : {}),
    ...(init.headers as Record<string, string> | undefined),
  };
  if (!SAFE_METHODS.has(method)) {
    // Double-submit CSRF (ADR-005): echo the readable csrf cookie back as a header.
    const csrf = readCookie(CSRF_COOKIE);
    if (csrf) headers["X-CSRF-Token"] = csrf;
  }

  let response: Response;
  try {
    response = await fetchImpl(`${API_BASE_URL}${path}`, {
      credentials: "include",
      ...init,
      method,
      headers,
    });
  } catch {
    throw new ApiError(0, "NETWORK_ERROR", "We couldn't reach the server. Check your connection.");
  }

  const body: unknown = await response.json().catch(() => null);

  if (!response.ok) {
    if (isErrorBody(body)) {
      throw new ApiError(
        response.status,
        body.error.code,
        body.error.message,
        body.error.details,
        body.meta?.request_id ?? null,
      );
    }
    throw new ApiError(response.status, "HTTP_ERROR", "Unexpected server response.");
  }
  return body as ApiEnvelope<T>;
}

import { describe, expect, it, vi } from "vitest";

import { ApiError, apiRequest, postJson, readCookie } from "./api";

describe("CSRF handling", () => {
  it("reads cookies by exact name", () => {
    expect(readCookie("lumora_csrf", "a=1; lumora_csrf=tok%3D; lumora_csrf_x=no")).toBe("tok=");
    expect(readCookie("missing", "a=1")).toBeNull();
  });

  it("sends the CSRF header on mutations but not on reads", async () => {
    document.cookie = "lumora_csrf=abc123; path=/";
    const fetchMock = vi
      .fn<typeof fetch>()
      .mockImplementation(async () => jsonResponse(200, { data: {}, meta: { request_id: null } }));

    await apiRequest("/me", {}, fetchMock);
    await apiRequest("/me", { method: "PATCH", body: "{}" }, fetchMock);

    const getHeaders = fetchMock.mock.calls[0]?.[1]?.headers as Record<string, string>;
    const patchHeaders = fetchMock.mock.calls[1]?.[1]?.headers as Record<string, string>;
    expect(getHeaders["X-CSRF-Token"]).toBeUndefined();
    expect(patchHeaders["X-CSRF-Token"]).toBe("abc123");
    expect(patchHeaders["Content-Type"]).toBe("application/json");
    document.cookie = "lumora_csrf=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/";
  });

  it("postJson serializes the body", async () => {
    const fetchMock = vi
      .fn<typeof fetch>()
      .mockResolvedValue(jsonResponse(201, { data: { ok: true }, meta: { request_id: null } }));
    vi.stubGlobal("fetch", fetchMock);
    await postJson("/bookings", { a: 1 });
    expect(fetchMock.mock.calls[0]?.[1]?.body).toBe('{"a":1}');
    expect(fetchMock.mock.calls[0]?.[1]?.method).toBe("POST");
    vi.unstubAllGlobals();
  });
});

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

describe("apiRequest", () => {
  it("returns the envelope on success and sends credentials", async () => {
    const fetchMock = vi
      .fn<typeof fetch>()
      .mockResolvedValue(jsonResponse(200, { data: { status: "ok" }, meta: { request_id: "r1" } }));

    const result = await apiRequest<{ status: string }>("/health/live", {}, fetchMock);

    expect(result.data.status).toBe("ok");
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/v1/health/live",
      expect.objectContaining({ credentials: "include" }),
    );
  });

  it("maps the error envelope to ApiError", async () => {
    const fetchMock = vi.fn<typeof fetch>().mockResolvedValue(
      jsonResponse(422, {
        error: {
          code: "VALIDATION_ERROR",
          message: "Some fields are invalid.",
          details: [{ field: "email", message: "Invalid email" }],
        },
        meta: { request_id: "r2" },
      }),
    );

    const error = await apiRequest("/bookings", { method: "POST" }, fetchMock).catch((e) => e);

    expect(error).toBeInstanceOf(ApiError);
    expect(error).toMatchObject({
      status: 422,
      code: "VALIDATION_ERROR",
      requestId: "r2",
      details: [{ field: "email", message: "Invalid email" }],
    });
  });

  it("reports network failures without leaking internals", async () => {
    const fetchMock = vi.fn<typeof fetch>().mockRejectedValue(new TypeError("Failed to fetch"));

    await expect(apiRequest("/health/live", {}, fetchMock)).rejects.toMatchObject({
      status: 0,
      code: "NETWORK_ERROR",
    });
  });

  it("handles non-JSON error responses", async () => {
    const fetchMock = vi
      .fn<typeof fetch>()
      .mockResolvedValue(new Response("<html>Bad gateway</html>", { status: 502 }));

    await expect(apiRequest("/health/live", {}, fetchMock)).rejects.toMatchObject({
      status: 502,
      code: "HTTP_ERROR",
    });
  });
});

import { describe, expect, it, vi } from "vitest";

import { ApiError, apiRequest } from "./api";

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

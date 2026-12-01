import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { ApiStatus } from "./ApiStatus";

function renderWithQuery() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return render(
    <QueryClientProvider client={client}>
      <ApiStatus />
    </QueryClientProvider>,
  );
}

describe("ApiStatus", () => {
  it("shows connected when the API is ready", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(JSON.stringify({ data: { status: "ok", database: "ok" }, meta: {} }), {
          status: 200,
        }),
      ),
    );
    renderWithQuery();
    expect(await screen.findByText("API and database connected")).toBeInTheDocument();
    vi.unstubAllGlobals();
  });

  it("shows the API error message when unavailable", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        new Response(
          JSON.stringify({
            error: {
              code: "SERVICE_UNAVAILABLE",
              message: "Database is not reachable.",
              details: [],
            },
            meta: { request_id: null },
          }),
          { status: 503 },
        ),
      ),
    );
    renderWithQuery();
    expect(
      await screen.findByText("API unavailable: Database is not reachable."),
    ).toBeInTheDocument();
    vi.unstubAllGlobals();
  });
});

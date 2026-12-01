import { useQuery } from "@tanstack/react-query";

import { packagesApi } from "~/services/endpoints";

/** Packages come from the API (database is the single source of truth; ADR-006). */
export function usePackages() {
  return useQuery({
    queryKey: ["packages"],
    queryFn: packagesApi.list,
    staleTime: 5 * 60_000,
    // One quick retry, then show the retry/WhatsApp state instead of ~7 s of skeletons.
    retry: 1,
  });
}

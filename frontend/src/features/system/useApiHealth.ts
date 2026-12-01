import { useQuery } from "@tanstack/react-query";

import { apiRequest } from "~/services/api";

export interface ReadyStatus {
  status: "ok";
  database: "ok";
}

export function useApiHealth() {
  return useQuery({
    queryKey: ["health", "ready"],
    queryFn: async () => (await apiRequest<ReadyStatus>("/health/ready")).data,
    retry: false,
    staleTime: 30_000,
  });
}

import { useQuery } from "@tanstack/react-query";

import { getSeries } from "../api/series";

export function useSeries(titleId: string) {
  return useQuery({
    queryKey: ["series", titleId],
    queryFn: ({ signal }) => getSeries(titleId, signal),
  });
}

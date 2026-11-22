import { useQuery } from "@tanstack/react-query";

import { getGenres } from "../api/genres";

export function useGenres() {
  return useQuery({
    queryKey: ["genres"],
    queryFn: ({ signal }) => getGenres(signal),
    staleTime: 10 * 60_000,
  });
}

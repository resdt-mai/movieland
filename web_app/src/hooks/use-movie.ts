import { useQuery } from "@tanstack/react-query";

import { getMovie } from "../api/movies";

export function useMovie(titleId: string) {
  return useQuery({
    queryKey: ["movie", titleId],
    queryFn: ({ signal }) => getMovie(titleId, signal),
  });
}

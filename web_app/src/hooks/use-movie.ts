import { useQuery } from "@tanstack/react-query";

import { getMovie } from "../api/movies";

export function useMovie(movieId: string) {
  return useQuery({
    queryKey: ["movie", movieId],
    queryFn: ({ signal }) => getMovie(movieId, signal),
  });
}

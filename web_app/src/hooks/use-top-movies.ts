import { useQuery } from "@tanstack/react-query";

import { getTopMovies } from "../api/top";

export function useTopMovies() {
  return useQuery({
    queryKey: ["top-movies"],
    queryFn: ({ signal }) => getTopMovies(signal),
  });
}

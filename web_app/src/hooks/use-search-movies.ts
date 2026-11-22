import { keepPreviousData, useQuery } from "@tanstack/react-query";

import { searchMovies } from "../api/movies";
import { SEARCH_MIN_LENGTH, SEARCH_RESULTS_COUNT } from "../config";

export function useSearchMovies(query: string) {
  return useQuery({
    queryKey: ["movie-search", query],
    queryFn: ({ signal }) =>
      searchMovies({ query, size: SEARCH_RESULTS_COUNT, signal }),
    enabled: query.length >= SEARCH_MIN_LENGTH,
    placeholderData: keepPreviousData,
  });
}

import { keepPreviousData, useQuery } from "@tanstack/react-query";

import { searchTitles } from "../api/titles";
import { SEARCH_MIN_LENGTH, SEARCH_RESULTS_COUNT } from "../config";

export function useSearchTitles(query: string) {
  return useQuery({
    queryKey: ["title-search", query],
    queryFn: ({ signal }) =>
      searchTitles({ query, size: SEARCH_RESULTS_COUNT, signal }),
    enabled: query.length >= SEARCH_MIN_LENGTH,
    placeholderData: keepPreviousData,
  });
}

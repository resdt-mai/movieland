import { keepPreviousData, useQuery } from "@tanstack/react-query";

import { getMovieCards } from "../api/movies";
import { PAGE_SIZE } from "../config";

export function useMovieCards(page: number, genreId?: string) {
  return useQuery({
    queryKey: [
      "movie-cards",
      { page, pageSize: PAGE_SIZE, genreId: genreId ?? null },
    ],
    queryFn: ({ signal }) =>
      getMovieCards({ page, pageSize: PAGE_SIZE, genreId, signal }),
    placeholderData: keepPreviousData,
  });
}

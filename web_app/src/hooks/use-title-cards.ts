import { keepPreviousData, useQuery } from "@tanstack/react-query";

import { getTitleCards } from "../api/titles";
import { PAGE_SIZE } from "../config";

export function useTitleCards(page: number, genreId?: string) {
  return useQuery({
    queryKey: [
      "title-cards",
      { page, pageSize: PAGE_SIZE, genreId: genreId ?? null },
    ],
    queryFn: ({ signal }) =>
      getTitleCards({ page, pageSize: PAGE_SIZE, genreId, signal }),
    placeholderData: keepPreviousData,
  });
}

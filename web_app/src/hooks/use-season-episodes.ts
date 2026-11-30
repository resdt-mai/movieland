import { useQuery } from "@tanstack/react-query";

import { getSeasonEpisodes } from "../api/series";

export function useSeasonEpisodes(
  titleId: string,
  seasonNumber: number | null,
) {
  return useQuery({
    queryKey: ["season-episodes", titleId, seasonNumber],
    queryFn: ({ signal }) =>
      getSeasonEpisodes(titleId, seasonNumber as number, signal),
    enabled: seasonNumber !== null,
    staleTime: 5 * 60_000,
  });
}

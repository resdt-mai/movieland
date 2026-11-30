import { useQuery } from "@tanstack/react-query";

import { getEpisode } from "../api/series";

export function useEpisode(
  titleId: string,
  seasonNumber: number,
  episodeNumber: number,
) {
  return useQuery({
    queryKey: ["episode", titleId, seasonNumber, episodeNumber],
    queryFn: ({ signal }) =>
      getEpisode(titleId, seasonNumber, episodeNumber, signal),
  });
}

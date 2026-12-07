import type { TitleType } from "../types/title";

export function getTitlePath(titleType: TitleType, titleId: string): string {
  const id = encodeURIComponent(titleId);
  return titleType === "TV_SERIES" ? `/series/${id}` : `/movie/${id}`;
}

export function getSeriesPath(
  titleId: string,
  season?: number,
  part?: number,
): string {
  const base = `/series/${encodeURIComponent(titleId)}`;
  const params = new URLSearchParams();

  if (season !== undefined) {
    params.set("season", String(season));
  }
  if (part !== undefined && part > 1) {
    params.set("part", String(part));
  }

  const query = params.toString();
  return query ? `${base}?${query}` : base;
}

export function getEpisodePath(
  titleId: string,
  season: number,
  episode: number,
): string {
  return `/series/${encodeURIComponent(titleId)}/seasons/${season}/episodes/${episode}`;
}

import type { TitleType } from "../types/title";

export const TOP_PATH = "/top";

export function getTitlePath(titleType: TitleType, titleId: string): string {
  const id = encodeURIComponent(titleId);
  return titleType === "TV_SERIES" ? `/series/${id}` : `/movie/${id}`;
}

export function getSeriesPath(titleId: string): string {
  return `/series/${encodeURIComponent(titleId)}`;
}

export function getSeasonPath(
  titleId: string,
  season: number,
  part?: number,
): string {
  const base = `/series/${encodeURIComponent(titleId)}/seasons/${season}`;
  return part !== undefined && part > 1 ? `${base}?part=${part}` : base;
}

export function getEpisodePath(
  titleId: string,
  season: number,
  episode: number,
): string {
  return `/series/${encodeURIComponent(titleId)}/seasons/${season}/episodes/${episode}`;
}

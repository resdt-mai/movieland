import { POSTER_SIZES, TMDB_IMAGE_BASE_URL } from "../config";

type PosterSize = (typeof POSTER_SIZES)[keyof typeof POSTER_SIZES];

export function getPosterUrl(
  posterPath: string | null,
  size: PosterSize,
): string | null {
  return posterPath ? `${TMDB_IMAGE_BASE_URL}/${size}${posterPath}` : null;
}

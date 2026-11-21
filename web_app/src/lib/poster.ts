import { BACKDROP_SIZES, POSTER_SIZES, TMDB_IMAGE_BASE_URL } from "../config";

type PosterSize = (typeof POSTER_SIZES)[keyof typeof POSTER_SIZES];
type BackdropSize = (typeof BACKDROP_SIZES)[keyof typeof BACKDROP_SIZES];

function getImageUrl(path: string | null, size: string): string | null {
  return path ? `${TMDB_IMAGE_BASE_URL}/${size}${path}` : null;
}

export function getPosterUrl(
  posterPath: string | null,
  size: PosterSize,
): string | null {
  return getImageUrl(posterPath, size);
}

export function getBackdropUrl(
  backdropPath: string | null,
  size: BackdropSize,
): string | null {
  return getImageUrl(backdropPath, size);
}

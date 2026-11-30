const env = import.meta.env;

function required(name: string, value: string | undefined): string {
  if (!value) {
    throw new Error(`Missing required environment variable: ${name}`);
  }
  return value;
}

export const API_BASE_URL = required(
  "VITE_API_BASE_URL",
  env.VITE_API_BASE_URL,
);

export const TMDB_IMAGE_BASE_URL = required(
  "VITE_TMDB_IMAGE_BASE_URL",
  env.VITE_TMDB_IMAGE_BASE_URL,
);

export const BACKDROP_SIZES = {
  hero: "w1280",
} as const;

export const POSTER_SIZES = {
  card: "w342",
  detail: "w500",
  thumb: "w154",
} as const;

export const STILL_SIZES = {
  thumb: "w185",
  detail: "w300",
} as const;

export const SITE_NAME = "MovieLand";

export const PAGE_SIZE = 24;
export const EPISODES_PART_SIZE = 50;

export const HERO_SLIDES_COUNT = 6;
export const HERO_AUTOPLAY_MS = 6000;
export const TOP_MOVIES_COUNT = 10;

export const SEARCH_MIN_LENGTH = 2;
export const SEARCH_RESULTS_COUNT = 8;
export const SEARCH_DEBOUNCE_MS = 300;

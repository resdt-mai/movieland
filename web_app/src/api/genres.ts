import type { Genre } from "../types/title";
import { getJson } from "./http";
import type { GenreDto } from "./titles";
import { toGenre } from "./titles";

const GENRES_PATH = "/genres";

interface GenresResponse {
  genres: GenreDto[];
}

const genreCollator = new Intl.Collator("ru", { sensitivity: "base" });

export async function getGenres(signal?: AbortSignal): Promise<Genre[]> {
  const data = await getJson<GenresResponse>(`${GENRES_PATH}/`, { signal });

  return data.genres
    .map(toGenre)
    .sort((a, b) => genreCollator.compare(a.name, b.name));
}

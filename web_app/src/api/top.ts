import { TOP_MOVIES_COUNT } from "../config";
import type { MovieCard } from "../types/movie";
import { getMovieCards } from "./movies";

export async function getTopMovies(signal?: AbortSignal): Promise<MovieCard[]> {
  // ЗАГЛУШКА: ручки «топ» пока нет, берутся первые карточки каталога.
  // Когда появится, заменить тело на запрос к ней с маппингом в MovieCard[].
  const page = await getMovieCards({
    page: 1,
    pageSize: TOP_MOVIES_COUNT,
    signal,
  });

  return page.cards;
}

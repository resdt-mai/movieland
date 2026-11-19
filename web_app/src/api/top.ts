import { TOP_MOVIES_COUNT } from "../config";
import type { MovieCard } from "../types/movie";
import { getTopNCards } from "./movies";

export async function getTopMovies(signal?: AbortSignal): Promise<MovieCard[]> {
  const page = await getTopNCards(TOP_MOVIES_COUNT, signal);
  return page.cards;
}

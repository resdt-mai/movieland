import { TOP_TITLES_COUNT } from "../config";
import type { TitleCard } from "../types/title";
import { getTopNCards } from "./titles";

export async function getTopTitles(signal?: AbortSignal): Promise<TitleCard[]> {
  const page = await getTopNCards(TOP_TITLES_COUNT, signal);
  return page.cards;
}

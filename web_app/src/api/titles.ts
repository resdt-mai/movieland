import type {
  Genre,
  TitleCard,
  TitlePage,
  TitleShelf,
  TitleType,
} from "../types/title";
import { getJson } from "./http";

const TITLES_PATH = "/titles";

export interface GenreDto {
  id: string;
  name: string;
}

export interface TitleCardDto {
  title_id: string;
  title_type: TitleType;
  name: string;
  poster_path: string | null;
  year: number | null;
  genres: GenreDto[];
}

interface TitleCardsResponse {
  cards: TitleCardDto[];
  total: number;
}

interface GetTitleCardsParams {
  page: number;
  pageSize: number;
  genreId?: string;
  signal?: AbortSignal;
}

export function toGenre(dto: GenreDto): Genre {
  return { id: dto.id, name: dto.name };
}

export function toTitleCard(dto: TitleCardDto): TitleCard {
  return {
    titleId: dto.title_id,
    titleType: dto.title_type,
    title: dto.name,
    posterPath: dto.poster_path,
    year: dto.year,
    genres: dto.genres.map(toGenre),
  };
}

export async function getTitleCards({
  page,
  pageSize,
  genreId,
  signal,
}: GetTitleCardsParams): Promise<TitlePage> {
  const data = await getJson<TitleCardsResponse>(`${TITLES_PATH}/`, {
    params: {
      page,
      page_size: pageSize,
      ...(genreId ? { genre_id: genreId } : {}),
    },
    signal,
  });

  return {
    cards: data.cards.map(toTitleCard),
    total: data.total,
  };
}

export async function getTopNCards(
  n: number,
  signal?: AbortSignal,
): Promise<TitleShelf> {
  const data = await getJson<{ cards: TitleCardDto[] }>(`${TITLES_PATH}/top`, {
    params: { n },
    signal,
  });

  return {
    cards: data.cards.map(toTitleCard),
  };
}

interface SearchTitlesParams {
  query: string;
  size: number;
  signal?: AbortSignal;
}

export async function searchTitles({
  query,
  size,
  signal,
}: SearchTitlesParams): Promise<TitleCard[]> {
  const data = await getJson<{ cards: TitleCardDto[] }>(
    `${TITLES_PATH}/search`,
    {
      params: { request: query, response_size: size },
      signal,
    },
  );

  return data.cards.map(toTitleCard);
}

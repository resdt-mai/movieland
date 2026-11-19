import type { Movie, MoviePage, MovieShelf, Player } from "../types/movie";
import { ApiError, getJson } from "./http";

const MOVIES_PATH = "/movies";

interface MovieCardDto {
  movie_id: string;
  title: string;
  poster_path: string | null;
}

interface PlayerDto {
  title: string;
  iframe_url: string;
}

interface MovieDto {
  movie_id: string;
  title: string;
  original_title: string;
  overview: string | null;
  poster_path: string | null;
  players: PlayerDto[];
}

interface MovieCardsResponse {
  cards: MovieCardDto[];
  total: number;
}

interface MovieResponse {
  movie: MovieDto | null;
}

interface GetMovieCardsParams {
  page: number;
  pageSize: number;
  signal?: AbortSignal;
}

export async function getMovieCards({
  page,
  pageSize,
  signal,
}: GetMovieCardsParams): Promise<MoviePage> {
  const data = await getJson<MovieCardsResponse>(`${MOVIES_PATH}/`, {
    params: { page, page_size: pageSize },
    signal,
  });

  return {
    cards: data.cards.map((card) => ({
      movieId: card.movie_id,
      title: card.title,
      posterPath: card.poster_path,
    })),
    total: data.total,
  };
}

export async function getTopNCards(
  n: number,
  signal?: AbortSignal,
): Promise<MovieShelf> {
  const data = await getJson<MovieCardsResponse>(`${MOVIES_PATH}/top`, {
    params: { n },
    signal,
  });

  return {
    cards: data.cards.map((card) => ({
      movieId: card.movie_id,
      title: card.title,
      posterPath: card.poster_path,
    })),
  };
}

const playerCollator = new Intl.Collator("ru", {
  sensitivity: "base",
  numeric: true,
});

function normalizeIframeUrl(url: string): string {
  return url.startsWith("//") ? `https:${url}` : url;
}

function toPlayers(dtos: PlayerDto[]): Player[] {
  return dtos
    .map((dto) => ({
      title: dto.title,
      iframeUrl: normalizeIframeUrl(dto.iframe_url),
    }))
    .sort((a, b) => playerCollator.compare(a.title, b.title));
}

export async function getMovie(
  movieId: string,
  signal?: AbortSignal,
): Promise<Movie | null> {
  try {
    const data = await getJson<MovieResponse>(
      `${MOVIES_PATH}/${encodeURIComponent(movieId)}`,
      { signal },
    );

    if (!data.movie) {
      return null;
    }

    return {
      movieId: data.movie.movie_id,
      title: data.movie.title,
      originalTitle: data.movie.original_title,
      overview: data.movie.overview,
      posterPath: data.movie.poster_path,
      players: toPlayers(data.movie.players),
    };
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) {
      return null;
    }
    throw error;
  }
}

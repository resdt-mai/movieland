import type { Movie, MoviePage, MovieShelf } from "../types/movie";
import { ApiError, getJson } from "./http";

const MOVIES_PATH = "/movies";

interface MovieCardDto {
  movie_id: string;
  title: string;
  poster_path: string | null;
}

interface MovieDto {
  id: string;
  title: string;
  original_title: string;
  overview: string | null;
  poster_path: string | null;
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

export async function getMovie(
  id: string,
  signal?: AbortSignal,
): Promise<Movie | null> {
  try {
    const data = await getJson<MovieResponse>(
      `${MOVIES_PATH}/${encodeURIComponent(id)}`,
      { signal },
    );

    if (!data.movie) {
      return null;
    }

    return {
      movieId: data.movie.id,
      title: data.movie.title,
      originalTitle: data.movie.original_title,
      overview: data.movie.overview,
      posterPath: data.movie.poster_path,
    };
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) {
      return null;
    }
    throw error;
  }
}

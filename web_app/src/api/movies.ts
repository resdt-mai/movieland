import type {
  Movie,
  MoviePage,
  MovieShelf,
  Player,
  MovieCard,
  Genre,
} from "../types/movie";
import { ApiError, getJson } from "./http";

const MOVIES_PATH = "/movies";

export interface GenreDto {
  id: string;
  name: string;
}

export interface MovieCardDto {
  movie_id: string;
  title: string;
  poster_path: string | null;
  year: number | null;
  genres: GenreDto[];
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
  year: number | null;
  is_adult: boolean;
  vote_average: number | null;
  runtime: number | null;
  genres: GenreDto[];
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
  genreId?: string;
  signal?: AbortSignal;
}

export function toGenre(dto: GenreDto): Genre {
  return { id: dto.id, name: dto.name };
}

export function toMovieCard(dto: MovieCardDto): MovieCard {
  return {
    movieId: dto.movie_id,
    title: dto.title,
    posterPath: dto.poster_path,
    year: dto.year,
    genres: dto.genres.map(toGenre),
  };
}

export async function getMovieCards({
  page,
  pageSize,
  genreId,
  signal,
}: GetMovieCardsParams): Promise<MoviePage> {
  const data = await getJson<MovieCardsResponse>(`${MOVIES_PATH}/`, {
    params: {
      page,
      page_size: pageSize,
      ...(genreId ? { genre_id: genreId } : {}),
    },
    signal,
  });

  return {
    cards: data.cards.map(toMovieCard),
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
    cards: data.cards.map(toMovieCard),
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
      year: data.movie.year,
      isAdult: data.movie.is_adult,
      voteAverage: data.movie.vote_average,
      runtime: data.movie.runtime,
      genres: data.movie.genres.map(toGenre),
      players: toPlayers(data.movie.players),
    };
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) {
      return null;
    }
    throw error;
  }
}

interface SearchMoviesParams {
  query: string;
  size: number;
  signal?: AbortSignal;
}

export async function searchMovies({
  query,
  size,
  signal,
}: SearchMoviesParams): Promise<MovieCard[]> {
  const data = await getJson<{ cards: MovieCardDto[] }>(
    `${MOVIES_PATH}/search`,
    { params: { request: query, response_size: size }, signal },
  );

  return data.cards.map(toMovieCard);
}

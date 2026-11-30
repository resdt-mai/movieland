import type {
  Movie,
  MoviePage,
  MovieShelf,
  Player,
  MovieCard,
  Genre,
  TitleType,
} from "../types/movie";
import { ApiError, getJson } from "./http";

const TITLES_PATH = "/titles";
const MOVIES_PATH = "/movies";

// Пока в каталоге показываем только фильмы; сериалы добавим следующим этапом.
const MOVIE_TYPE: TitleType = "MOVIE";

const DEFAULT_PLAYER_TITLE = "Основной плеер";

export interface GenreDto {
  id: string;
  name: string;
}

export interface MovieCardDto {
  title_id: string;
  title_type: TitleType;
  name: string;
  poster_path: string | null;
  year: number | null;
  genres: GenreDto[];
}

interface PlayerDto {
  translation_title: string | null;
  iframe_url: string;
}

interface MovieDto {
  title_id: string;
  name: string;
  original_name: string;
  overview: string | null;
  poster_path: string | null;
  backdrop_path: string | null;
  year: number | null;
  genres: GenreDto[];
  is_adult: boolean;
  budget: number | null;
  revenue: number | null;
  popularity: number | null;
  vote_average: number | null;
  vote_count: number | null;
  runtime: number | null;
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
    movieId: dto.title_id,
    titleType: dto.title_type,
    title: dto.name,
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
  const data = await getJson<MovieCardsResponse>(`${TITLES_PATH}/`, {
    params: {
      page,
      page_size: pageSize,
      title_type: MOVIE_TYPE,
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
  const data = await getJson<{ cards: MovieCardDto[] }>(`${TITLES_PATH}/top`, {
    params: { n, title_type: MOVIE_TYPE },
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
      title: dto.translation_title ?? DEFAULT_PLAYER_TITLE,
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
      movieId: data.movie.title_id,
      title: data.movie.name,
      originalTitle: data.movie.original_name,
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
    `${TITLES_PATH}/search`,
    {
      params: {
        request: query,
        response_size: size,
        title_type: MOVIE_TYPE,
      },
      signal,
    },
  );

  return data.cards.map(toMovieCard);
}

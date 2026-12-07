import type { Movie } from "../types/title";
import { ApiError, getJson } from "./http";
import { toPlayers } from "./players";
import type { PlayerDto } from "./players";
import { toGenre } from "./titles";
import type { GenreDto } from "./titles";

const MOVIES_PATH = "/movies";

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

interface MovieResponse {
  movie: MovieDto | null;
}

export async function getMovie(
  titleId: string,
  signal?: AbortSignal,
): Promise<Movie | null> {
  try {
    const data = await getJson<MovieResponse>(
      `${MOVIES_PATH}/${encodeURIComponent(titleId)}`,
      { signal },
    );

    if (!data.movie) {
      return null;
    }

    return {
      titleId: data.movie.title_id,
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

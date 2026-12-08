import type {
  Episode,
  EpisodeListItem,
  SeasonSummary,
  Series,
  SeriesStatus,
} from "../types/series";
import { getJson } from "./http";
import { toGenre } from "./titles";
import type { GenreDto } from "./titles";
import { toPlayers } from "./players";
import type { PlayerDto } from "./players";

const SERIES_PATH = "/series";

interface SeasonSummaryDto {
  number: number;
  episode_count: number;
  name: string | null;
  poster_path: string | null;
}

interface SeriesDto {
  title_id: string;
  name: string;
  original_name: string;
  overview: string | null;
  poster_path: string | null;
  backdrop_path: string | null;
  year: number | null;
  genres: GenreDto[];
  is_adult: boolean;
  status: SeriesStatus;
  popularity: number | null;
  vote_average: number | null;
  vote_count: number | null;
  runtime: number | null;
  seasons: SeasonSummaryDto[];
}

interface EpisodeListItemDto {
  number: number;
  name: string | null;
  overview?: string | null;
  still_path: string | null;
  air_date: string | null;
  runtime: number | null;
}

interface EpisodeDto extends EpisodeListItemDto {
  overview: string | null;
  players: PlayerDto[];
}

function toSeasonSummary(dto: SeasonSummaryDto): SeasonSummary {
  return {
    number: dto.number,
    episodeCount: dto.episode_count,
    name: dto.name,
    posterPath: dto.poster_path,
  };
}

function toEpisodeListItem(dto: EpisodeListItemDto): EpisodeListItem {
  return {
    number: dto.number,
    name: dto.name,
    overview: dto.overview ?? null,
    stillPath: dto.still_path,
    airDate: dto.air_date,
    runtime: dto.runtime,
  };
}

function seasonPath(titleId: string, seasonNumber: number): string {
  return `${SERIES_PATH}/${encodeURIComponent(titleId)}/seasons/${seasonNumber}/episodes`;
}

export async function getSeries(
  titleId: string,
  signal?: AbortSignal,
): Promise<Series | null> {
  const data = await getJson<{ series: SeriesDto | null }>(
    `${SERIES_PATH}/${encodeURIComponent(titleId)}`,
    { signal },
  );

  if (!data.series) {
    return null;
  }

  const dto = data.series;
  return {
    titleId: dto.title_id,
    title: dto.name,
    originalTitle: dto.original_name,
    overview: dto.overview,
    posterPath: dto.poster_path,
    backdropPath: dto.backdrop_path,
    year: dto.year,
    genres: dto.genres.map(toGenre),
    isAdult: dto.is_adult,
    status: dto.status,
    voteAverage: dto.vote_average,
    runtime: dto.runtime,
    seasons: dto.seasons.map(toSeasonSummary),
  };
}

export async function getSeasonEpisodes(
  titleId: string,
  seasonNumber: number,
  signal?: AbortSignal,
): Promise<EpisodeListItem[]> {
  const data = await getJson<{ episodes: EpisodeListItemDto[] }>(
    seasonPath(titleId, seasonNumber),
    { signal },
  );

  return data.episodes.map(toEpisodeListItem);
}

export async function getEpisode(
  titleId: string,
  seasonNumber: number,
  episodeNumber: number,
  signal?: AbortSignal,
): Promise<Episode | null> {
  const data = await getJson<{ episode: EpisodeDto | null }>(
    `${seasonPath(titleId, seasonNumber)}/${episodeNumber}`,
    { signal },
  );

  if (!data.episode) {
    return null;
  }

  return {
    ...toEpisodeListItem(data.episode),
    overview: data.episode.overview,
    players: toPlayers(data.episode.players),
  };
}

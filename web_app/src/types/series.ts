import type { Genre, Player } from "./title";

export type SeriesStatus = "RUNNING" | "COMPLETED";

export interface SeasonSummary {
  number: number;
  episodeCount: number;
  name: string | null;
  posterPath: string | null;
}

export interface Series {
  titleId: string;
  title: string;
  originalTitle: string;
  overview: string | null;
  posterPath: string | null;
  backdropPath: string | null;
  year: number | null;
  genres: Genre[];
  isAdult: boolean;
  status: SeriesStatus;
  voteAverage: number | null;
  runtime: number | null;
  seasons: SeasonSummary[];
}

export interface EpisodeListItem {
  number: number;
  name: string | null;
  overview: string | null;
  stillPath: string | null;
  airDate: string | null;
  runtime: number | null;
}

export interface Episode {
  number: number;
  name: string | null;
  overview: string | null;
  stillPath: string | null;
  airDate: string | null;
  runtime: number | null;
  players: Player[];
}

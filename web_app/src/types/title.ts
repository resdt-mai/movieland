export type TitleType = "MOVIE" | "TV_SERIES";

export interface Genre {
  id: string;
  name: string;
}

export interface TitleCard {
  titleId: string;
  titleType: TitleType;
  title: string;
  posterPath: string | null;
  year: number | null;
  genres: Genre[];
}

export interface Player {
  title: string;
  iframeUrl: string;
}

export interface Movie {
  titleId: string;
  title: string;
  originalTitle: string;
  overview: string | null;
  posterPath: string | null;
  year: number | null;
  isAdult: boolean;
  voteAverage: number | null;
  runtime: number | null;
  genres: Genre[];
  players: Player[];
}

export interface TitlePage {
  cards: TitleCard[];
  total: number;
}

export interface TitleShelf {
  cards: TitleCard[];
}

export interface HeroSlide {
  titleId: string;
  titleType: TitleType;
  title: string;
  overview: string;
  backdropPath: string;
  year: number | null;
  genres: Genre[];
}

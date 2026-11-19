export interface MovieCard {
  movieId: string;
  title: string;
  posterPath: string | null;
}

export interface Player {
  title: string;
  iframeUrl: string;
}

export interface Movie {
  movieId: string;
  title: string;
  originalTitle: string;
  overview: string | null;
  posterPath: string | null;
  players: Player[];
}

export interface MoviePage {
  cards: MovieCard[];
  total: number;
}

export interface MovieShelf {
  cards: MovieCard[];
}

export interface HeroSlide {
  movieId: string;
  title: string;
  overview: string | null;
  posterPath: string | null;
}

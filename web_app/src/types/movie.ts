export interface MovieCard {
  movieId: string;
  title: string;
  posterPath: string | null;
}

export interface Movie {
  movieId: string;
  title: string;
  originalTitle: string;
  overview: string | null;
  posterPath: string | null;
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

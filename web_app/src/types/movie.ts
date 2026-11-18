export interface MovieCard {
  id: string;
  title: string;
  posterPath: string | null;
}

export interface Movie {
  id: string;
  title: string;
  originalTitle: string;
  overview: string | null;
  posterPath: string | null;
}

export interface MoviePage {
  cards: MovieCard[];
  total: number;
}

export interface HeroSlide {
  id: string;
  title: string;
  overview: string | null;
  posterPath: string | null;
}

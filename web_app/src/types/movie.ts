export interface MovieCard {
  movie_id: string;
  title: string;
  posterPath: string | null;
}

export interface Movie {
  movie_id: string;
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
  movie_id: string;
  title: string;
  overview: string | null;
  posterPath: string | null;
}

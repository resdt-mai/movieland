import { formatRuntime } from "../lib/format";
import type { Movie } from "../types/movie";
import { TitleDetails } from "./title-details";

interface MovieDetailsProps {
  movie: Movie;
}

export function MovieDetails({ movie }: MovieDetailsProps) {
  const facts: string[] = [];
  if (movie.year) {
    facts.push(String(movie.year));
  }
  if (movie.runtime) {
    facts.push(formatRuntime(movie.runtime));
  }

  return (
    <TitleDetails
      title={movie.title}
      originalTitle={movie.originalTitle}
      overview={movie.overview}
      posterPath={movie.posterPath}
      isAdult={movie.isAdult}
      voteAverage={movie.voteAverage}
      genres={movie.genres}
      facts={facts}
    />
  );
}

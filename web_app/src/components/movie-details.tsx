import { formatRuntime } from "../lib/format";
import type { OriginState } from "../lib/navigation";
import type { Movie } from "../types/title";
import { TitleDetails } from "./title-details";

interface MovieDetailsProps {
  movie: Movie;
  backTo: string;
  backLabel?: string;
  backState?: OriginState;
}

export function MovieDetails({
  movie,
  backTo,
  backLabel,
  backState,
}: MovieDetailsProps) {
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
      backTo={backTo}
      backLabel={backLabel}
      backState={backState}
    />
  );
}

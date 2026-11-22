import { POSTER_SIZES } from "../config";
import { formatRating, formatRuntime } from "../lib/format";
import { getPosterUrl } from "../lib/poster";
import type { Movie } from "../types/movie";
import { Container } from "./container";

interface MovieDetailsProps {
  movie: Movie;
}

function StarIcon() {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="currentColor"
      aria-hidden="true"
      className="size-4 text-amber-400"
    >
      <path d="M12 2.5l2.9 6.1 6.6.8-4.9 4.6 1.3 6.6L12 17.3 6.1 20.6l1.3-6.6L2.5 9.4l6.6-.8L12 2.5z" />
    </svg>
  );
}

export function MovieDetails({ movie }: MovieDetailsProps) {
  const backdropUrl = getPosterUrl(movie.posterPath, POSTER_SIZES.card);
  const posterUrl = getPosterUrl(movie.posterPath, POSTER_SIZES.detail);
  const showOriginalTitle =
    movie.originalTitle !== "" && movie.originalTitle !== movie.title;

  const facts: string[] = [];
  if (movie.year) {
    facts.push(String(movie.year));
  }
  if (movie.runtime) {
    facts.push(formatRuntime(movie.runtime));
  }
  const rating =
    movie.voteAverage !== null && movie.voteAverage > 0
      ? formatRating(movie.voteAverage)
      : null;

  return (
    <section className="relative isolate overflow-hidden">
      {backdropUrl && (
        <img
          src={backdropUrl}
          alt=""
          className="absolute inset-0 -z-20 h-full w-full scale-125 object-cover blur-3xl"
        />
      )}
      <div className="absolute inset-0 -z-10 bg-linear-to-t from-neutral-950 via-neutral-950/50 to-neutral-950/70" />

      <Container className="flex flex-col items-center gap-8 py-12 md:flex-row md:items-start md:gap-12 md:py-16">
        <div className="w-48 shrink-0 sm:w-64 lg:w-80">
          {posterUrl ? (
            <img
              src={posterUrl}
              alt={`Постер: ${movie.title}`}
              className="w-full rounded-xl shadow-2xl"
            />
          ) : (
            <div className="flex aspect-2/3 items-center justify-center rounded-xl bg-neutral-800 p-4 text-center text-neutral-400">
              Постера нет
            </div>
          )}
        </div>

        <div className="max-w-2xl text-center md:text-left">
          <h1 className="text-3xl font-bold tracking-tight sm:text-5xl">
            {movie.title}
          </h1>
          {showOriginalTitle && (
            <p className="mt-2 text-lg text-neutral-400">
              {movie.originalTitle}
            </p>
          )}

          <div className="mt-4 flex flex-wrap items-center justify-center gap-x-4 gap-y-2 text-sm text-neutral-300 md:justify-start">
            {movie.isAdult && (
              <span className="rounded border border-white/60 px-1.5 py-0.5 text-xs font-semibold text-white">
                18+
              </span>
            )}
            {facts.map((fact) => (
              <span key={fact}>{fact}</span>
            ))}
            {rating !== null && (
              <span className="inline-flex items-center gap-1.5">
                <StarIcon />
                <span className="font-semibold text-white">{rating}</span>
                <span className="text-neutral-400">TMDB</span>
              </span>
            )}
          </div>

          {movie.genres.length > 0 && (
            <ul
              aria-label="Жанры"
              className="mt-3 flex flex-wrap justify-center gap-2 md:justify-start"
            >
              {movie.genres.map((genre) => (
                <li
                  key={genre.id}
                  className="rounded-full bg-white/10 px-3 py-1 text-xs text-neutral-200"
                >
                  {genre.name}
                </li>
              ))}
            </ul>
          )}

          <p className="mt-6 text-base leading-relaxed text-neutral-200">
            {movie.overview ?? "Описание отсутствует."}
          </p>
        </div>
      </Container>
    </section>
  );
}

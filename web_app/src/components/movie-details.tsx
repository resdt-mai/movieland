import { Link } from "react-router";

import { POSTER_SIZES } from "../config";
import { getPosterUrl } from "../lib/poster";
import type { Movie } from "../types/movie";
import { Container } from "./container";

interface MovieDetailsProps {
  movie: Movie;
}

export function MovieDetails({ movie }: MovieDetailsProps) {
  const backdropUrl = getPosterUrl(movie.posterPath, POSTER_SIZES.card);
  const posterUrl = getPosterUrl(movie.posterPath, POSTER_SIZES.detail);
  const showOriginalTitle =
    movie.originalTitle !== "" && movie.originalTitle !== movie.title;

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
          <Link
            to="/movies"
            className="text-sm text-neutral-400 transition-colors hover:text-white"
          >
            ← Все фильмы
          </Link>
          <h1 className="mt-4 text-3xl font-bold tracking-tight sm:text-5xl">
            {movie.title}
          </h1>
          {showOriginalTitle && (
            <p className="mt-2 text-lg text-neutral-400">
              {movie.originalTitle}
            </p>
          )}
          <p className="mt-6 text-base leading-relaxed text-neutral-200">
            {movie.overview ?? "Описание отсутствует."}
          </p>
        </div>
      </Container>
    </section>
  );
}

import { Link } from "react-router";

import { POSTER_SIZES } from "../config";
import { getPosterUrl } from "../lib/poster";
import { getTitlePath } from "../lib/routes";
import { PosterImage } from "./poster-image";
import type { MovieCard } from "../types/movie";

interface MovieMiniCardProps {
  movie: MovieCard;
}

export function MovieMiniCard({ movie }: MovieMiniCardProps) {
  const posterUrl = getPosterUrl(movie.posterPath, POSTER_SIZES.thumb);
  const meta = [
    movie.year,
    ...movie.genres.slice(0, 3).map((genre) => genre.name),
  ]
    .filter((item) => item !== null)
    .join(" · ");

  return (
    <Link
      to={getTitlePath(movie.titleType, movie.movieId)}
      className="group flex items-center gap-4 px-4 py-3 transition-colors hover:bg-white/5"
    >
      <div className="aspect-2/3 w-11 shrink-0 overflow-hidden rounded bg-neutral-800">
        {posterUrl && (
          <PosterImage
            src={posterUrl}
            fallback={null}
            className="size-full object-cover"
          />
        )}
      </div>
      <div className="min-w-0 flex-1">
        <h2 className="truncate text-base font-medium text-neutral-100">
          {movie.title}
        </h2>
        {meta && (
          <p className="mt-0.5 truncate text-sm text-neutral-400">{meta}</p>
        )}
      </div>
      <svg
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth={2}
        strokeLinecap="round"
        strokeLinejoin="round"
        aria-hidden="true"
        className="size-4 shrink-0 text-neutral-600 transition-colors group-hover:text-neutral-300"
      >
        <path d="M9 5l7 7-7 7" />
      </svg>
    </Link>
  );
}

import { Link } from "react-router";

import { capitalize } from "../lib/format";
import { getGenreGradient } from "../lib/genre-color";
import type { Genre } from "../types/movie";

interface GenreCardProps {
  genre: Genre;
  index: number;
}

export function GenreCard({ genre, index }: GenreCardProps) {
  return (
    <Link
      to={`/genres/${encodeURIComponent(genre.id)}`}
      className="group relative flex aspect-2/3 items-end overflow-hidden rounded-lg ring-1 ring-white/10"
    >
      <div
        aria-hidden="true"
        style={{ backgroundImage: getGenreGradient(index) }}
        className="absolute inset-0 transition-transform duration-200 group-hover:scale-105"
      />
      <span className="relative p-3 text-lg font-bold text-balance text-white">
        {capitalize(genre.name)}
      </span>
    </Link>
  );
}

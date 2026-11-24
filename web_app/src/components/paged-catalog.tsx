import { useEffect } from "react";
import { Navigate, useSearchParams } from "react-router";

import { PAGE_SIZE } from "../config";
import { CARD_RADIUS_CLASS } from "../lib/grid";
import { useMovieCards } from "../hooks/use-movie-cards";
import { MovieCard } from "./movie-card";
import { Pagination } from "./pagination";

import { MOVIE_GRID_CLASS as GRID_CLASS } from "../lib/grid";

function parsePage(value: string | null): number {
  const page = Number(value);
  return Number.isInteger(page) && page >= 1 ? page : 1;
}

interface PagedCatalogProps {
  basePath: string;
  genreId?: string;
}

export function PagedCatalog({ basePath, genreId }: PagedCatalogProps) {
  const [searchParams] = useSearchParams();
  const page = parsePage(searchParams.get("page"));
  const { data, isPending, isError, isPlaceholderData, refetch } =
    useMovieCards(page, genreId);

  const createHref = (target: number) =>
    target === 1 ? basePath : `${basePath}?page=${target}`;

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [page]);

  if (isPending) {
    return (
      <div className={GRID_CLASS} aria-busy="true">
        {Array.from({ length: PAGE_SIZE }, (_, index) => (
          <div
            key={index}
            className={`aspect-2/3 animate-pulse bg-neutral-800 ${CARD_RADIUS_CLASS}`}
          />
        ))}
      </div>
    );
  }

  if (isError) {
    return (
      <div className="flex flex-col items-center gap-4 py-16">
        <p className="text-neutral-400">Не удалось загрузить каталог.</p>
        <button
          type="button"
          onClick={() => void refetch()}
          className="rounded-md bg-neutral-800 px-4 py-2 text-sm hover:bg-neutral-700"
        >
          Повторить
        </button>
      </div>
    );
  }

  const totalPages = Math.ceil(data.total / PAGE_SIZE);

  if (!isPlaceholderData && totalPages > 0 && page > totalPages) {
    return <Navigate to={createHref(totalPages)} replace />;
  }

  if (data.cards.length === 0) {
    return (
      <p className="py-16 text-center text-neutral-400">Фильмов пока нет.</p>
    );
  }

  return (
    <div className="space-y-8">
      <div
        className={`${GRID_CLASS} transition-opacity ${isPlaceholderData ? "opacity-60" : ""}`}
      >
        {data.cards.map((movie) => (
          <MovieCard key={movie.movieId} movie={movie} />
        ))}
      </div>
      <Pagination page={page} totalPages={totalPages} createHref={createHref} />
    </div>
  );
}

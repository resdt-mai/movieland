import { useEffect } from "react";
import { Navigate, useSearchParams } from "react-router";

import { Container } from "../components/container";
import { MovieCard } from "../components/movie-card";
import { Pagination } from "../components/pagination";
import { PAGE_SIZE } from "../config";
import { useMovieCards } from "../hooks/use-movie-cards";

const GRID_CLASS =
  "grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6";

function parsePage(value: string | null): number {
  const page = Number(value);
  return Number.isInteger(page) && page >= 1 ? page : 1;
}

function createHref(page: number): string {
  return page === 1 ? "/movies" : `/movies?page=${page}`;
}

function CatalogContent() {
  const [searchParams] = useSearchParams();
  const page = parsePage(searchParams.get("page"));
  const { data, isPending, isError, isPlaceholderData, refetch } =
    useMovieCards(page);

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [page]);

  if (isPending) {
    return (
      <div className={GRID_CLASS} aria-busy="true">
        {Array.from({ length: PAGE_SIZE }, (_, index) => (
          <div
            key={index}
            className="aspect-2/3 animate-pulse rounded-lg bg-neutral-800"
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
        {data.cards.map((card) => (
          <MovieCard key={card.movie_id} movie={card} />
        ))}
      </div>
      <Pagination page={page} totalPages={totalPages} createHref={createHref} />
    </div>
  );
}

export function CatalogPage() {
  return (
    <Container className="py-8">
      <h1 className="mb-6 text-3xl font-bold">Все фильмы</h1>
      <CatalogContent />
    </Container>
  );
}

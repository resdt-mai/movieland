import { useSearchMovies } from "../hooks/use-search-movies";
import { MovieMiniCard } from "./movie-mini-card";

const PANEL_CLASS =
  "mx-auto max-w-3xl divide-y divide-white/5 overflow-hidden rounded-2xl bg-neutral-900/70 ring-1 ring-white/10";

interface SearchResultsProps {
  query: string;
}

export function SearchResults({ query }: SearchResultsProps) {
  const { data, isPending, isError, isPlaceholderData, refetch } =
    useSearchMovies(query);

  if (isPending) {
    return (
      <ul className={PANEL_CLASS} aria-busy="true">
        {Array.from({ length: 5 }, (_, index) => (
          <li key={index} className="flex items-center gap-4 px-4 py-3">
            <div className="aspect-2/3 w-11 animate-pulse rounded bg-neutral-800" />
            <div className="flex-1 space-y-2">
              <div className="h-4 w-1/2 animate-pulse rounded bg-neutral-800" />
              <div className="h-3 w-1/3 animate-pulse rounded bg-neutral-800" />
            </div>
          </li>
        ))}
      </ul>
    );
  }

  if (isError) {
    return (
      <div className="flex flex-col items-center gap-4 py-8">
        <p className="text-neutral-400">Не удалось выполнить поиск.</p>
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

  if (data.length === 0) {
    return (
      <p className="py-8 text-center text-neutral-400">
        Ничего не найдено по запросу «{query}».
      </p>
    );
  }

  return (
    <ul
      className={`${PANEL_CLASS} transition-opacity ${
        isPlaceholderData ? "opacity-60" : ""
      }`}
    >
      {data.map((movie) => (
        <li key={movie.movieId}>
          <MovieMiniCard movie={movie} />
        </li>
      ))}
    </ul>
  );
}

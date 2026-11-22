import { useGenres } from "../hooks/use-genres";
import { MOVIE_GRID_CLASS } from "../lib/grid";
import { GenreCard } from "./genre-card";

export function GenreGrid() {
  const { data, isPending, isError, refetch } = useGenres();

  if (isPending) {
    return (
      <ul className={MOVIE_GRID_CLASS} aria-busy="true">
        {Array.from({ length: 12 }, (_, index) => (
          <li
            key={index}
            className="aspect-2/3 animate-pulse rounded-lg bg-neutral-800"
          />
        ))}
      </ul>
    );
  }

  if (isError) {
    return (
      <div className="flex flex-col items-center gap-4 py-8">
        <p className="text-neutral-400">Не удалось загрузить жанры.</p>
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
    return null;
  }

  return (
    <section aria-labelledby="genres-title">
      <h2 id="genres-title" className="mb-4 text-2xl font-bold">
        Жанры
      </h2>
      <ul className={MOVIE_GRID_CLASS}>
        {data.map((genre, index) => (
          <li key={genre.id}>
            <GenreCard genre={genre} index={index} />
          </li>
        ))}
      </ul>
    </section>
  );
}

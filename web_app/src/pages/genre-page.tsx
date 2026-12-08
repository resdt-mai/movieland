import { Link, useParams } from "react-router";

import { Container } from "../components/container";
import { PagedCatalog } from "../components/paged-catalog";
import { BackButton } from "../components/back-button";
import { useGenres } from "../hooks/use-genres";
import { capitalize } from "../lib/format";

export function GenrePage() {
  const { genreId = "" } = useParams();
  const { data: genres, isPending, isError, refetch } = useGenres();

  if (isPending) {
    return (
      <Container className="py-8">
        <div className="mb-6 h-9 w-48 animate-pulse rounded bg-neutral-800" />
      </Container>
    );
  }

  if (isError) {
    return (
      <Container className="flex flex-col items-center gap-4 py-16">
        <p className="text-neutral-400">Не удалось загрузить жанр.</p>
        <button
          type="button"
          onClick={() => void refetch()}
          className="rounded-md bg-neutral-800 px-4 py-2 text-sm hover:bg-neutral-700"
        >
          Повторить
        </button>
      </Container>
    );
  }

  const genre = genres.find((item) => item.id === genreId);

  if (!genre) {
    return (
      <Container className="flex flex-col items-center gap-4 py-16">
        <h1 className="text-2xl font-bold">Жанр не найден</h1>
        <Link
          to="/search"
          className="rounded-md bg-neutral-800 px-4 py-2 text-sm hover:bg-neutral-700"
        >
          К поиску
        </Link>
      </Container>
    );
  }

  return (
    <Container className="py-8">
      <div className="mb-4">
        <BackButton to="/search" label="Поиск" />
      </div>
      <h1 className="mb-6 text-3xl font-bold">{capitalize(genre.name)}</h1>
      <PagedCatalog
        key={genre.id}
        basePath={`/genres/${encodeURIComponent(genre.id)}`}
        genreId={genre.id}
      />
    </Container>
  );
}

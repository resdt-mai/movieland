import { useEffect } from "react";
import { Link, useParams } from "react-router";

import { Container } from "../components/container";
import { MovieDetails } from "../components/movie-details";
import { PlayerSection } from "../components/player-section";
import { SITE_NAME } from "../config";
import { useIncomingOrigin } from "../hooks/use-origin";
import { useMovie } from "../hooks/use-movie";

function MovieSkeleton() {
  return (
    <Container className="flex flex-col items-center gap-8 py-12 md:flex-row md:items-start md:gap-12 md:py-16">
      <div
        aria-busy="true"
        className="aspect-2/3 w-48 shrink-0 animate-pulse rounded-xl bg-neutral-800 sm:w-64 lg:w-80"
      />
      <div className="w-full max-w-2xl space-y-4">
        <div className="h-10 w-2/3 animate-pulse rounded bg-neutral-800" />
        <div className="h-4 w-full animate-pulse rounded bg-neutral-800" />
        <div className="h-4 w-full animate-pulse rounded bg-neutral-800" />
        <div className="h-4 w-1/2 animate-pulse rounded bg-neutral-800" />
      </div>
    </Container>
  );
}

export function MoviePage() {
  const { titleId = "" } = useParams();
  const { data: movie, isPending, isError, refetch } = useMovie(titleId);
  const origin = useIncomingOrigin();

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [titleId]);

  if (isPending) {
    return <MovieSkeleton />;
  }

  if (isError) {
    return (
      <Container className="flex flex-col items-center gap-4 py-16">
        <p className="text-neutral-400">Не удалось загрузить фильм.</p>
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

  if (!movie) {
    return (
      <Container className="flex flex-col items-center gap-4 py-16">
        <h1 className="text-2xl font-bold">Фильм не найден</h1>
        <Link
          to="/movies"
          className="rounded-md bg-neutral-800 px-4 py-2 text-sm hover:bg-neutral-700"
        >
          К каталогу
        </Link>
      </Container>
    );
  }

  return (
    <>
      <title>{`${movie.title} — ${SITE_NAME}`}</title>
      <MovieDetails
        movie={movie}
        backTo={origin?.path ?? "/movies"}
        backLabel={origin?.label ?? "Каталог"}
      />
      <PlayerSection
        key={movie.titleId}
        title={movie.title}
        players={movie.players}
      />
    </>
  );
}

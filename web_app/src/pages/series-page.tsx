import { useEffect } from "react";
import { Link, useParams } from "react-router";

import { Container } from "../components/container";
import { SeasonsShelf } from "../components/seasons-shelf";
import { TitleDetails } from "../components/title-details";
import { SITE_NAME } from "../config";
import { useSeries } from "../hooks/use-series";
import { useIncomingOrigin } from "../hooks/use-origin";
import { formatRuntime } from "../lib/format";
import type { SeriesStatus } from "../types/series";

const STATUS_LABELS: Record<SeriesStatus, string> = {
  RUNNING: "Выходит",
  COMPLETED: "Завершён",
};

function SeriesSkeleton() {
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

export function SeriesPage() {
  const { titleId = "" } = useParams();
  const { data: series, isPending, isError, refetch } = useSeries(titleId);
  const origin = useIncomingOrigin();

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [titleId]);

  if (isPending) {
    return <SeriesSkeleton />;
  }

  if (isError) {
    return (
      <Container className="flex flex-col items-center gap-4 py-16">
        <p className="text-neutral-400">Не удалось загрузить сериал.</p>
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

  if (!series) {
    return (
      <Container className="flex flex-col items-center gap-4 py-16">
        <h1 className="text-2xl font-bold">Сериал не найден</h1>
        <Link
          to="/movies"
          className="rounded-md bg-neutral-800 px-4 py-2 text-sm hover:bg-neutral-700"
        >
          К каталогу
        </Link>
      </Container>
    );
  }

  const facts: string[] = [];
  if (series.year) {
    facts.push(String(series.year));
  }
  facts.push(STATUS_LABELS[series.status]);
  if (series.runtime) {
    facts.push(`${formatRuntime(series.runtime)} / серия`);
  }

  return (
    <>
      <title>{`${series.title} — ${SITE_NAME}`}</title>
      <TitleDetails
        title={series.title}
        originalTitle={series.originalTitle}
        overview={series.overview}
        posterPath={series.posterPath}
        isAdult={series.isAdult}
        voteAverage={series.voteAverage}
        genres={series.genres}
        facts={facts}
        backTo={origin?.path ?? "/movies"}
        backLabel={origin?.label ?? "Каталог"}
      />
      <SeasonsShelf
        key={series.titleId}
        titleId={series.titleId}
        seasons={series.seasons}
        origin={origin}
      />
    </>
  );
}

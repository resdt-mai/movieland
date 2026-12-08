import { useEffect } from "react";
import { Link, useLocation, useParams, useSearchParams } from "react-router";

import { Container } from "../components/container";
import { SeasonEpisodes } from "../components/season-episodes";
import { TitleDetails } from "../components/title-details";
import { SITE_NAME } from "../config";
import { useIncomingOrigin } from "../hooks/use-origin";
import { useSeries } from "../hooks/use-series";
import { pluralize, seasonCustomName, seasonLabel } from "../lib/format";
import { makeOriginState } from "../lib/navigation";
import { getSeriesPath } from "../lib/routes";

function parseInteger(value: string | null, min: number): number | null {
  if (value === null || value === "") {
    return null;
  }
  const parsed = Number(value);
  return Number.isInteger(parsed) && parsed >= min ? parsed : null;
}

function SeasonSkeleton() {
  return (
    <Container className="flex flex-col items-center gap-8 py-12 md:flex-row md:items-start md:gap-12 md:py-16">
      <div
        aria-busy="true"
        className="aspect-2/3 w-48 shrink-0 animate-pulse rounded-xl bg-neutral-800 sm:w-64 lg:w-80"
      />
      <div className="w-full max-w-2xl space-y-4">
        <div className="h-10 w-2/3 animate-pulse rounded bg-neutral-800" />
        <div className="h-4 w-1/2 animate-pulse rounded bg-neutral-800" />
      </div>
    </Container>
  );
}

export function SeasonPage() {
  const { titleId = "", season = "" } = useParams();
  const seasonNumber = parseInteger(season, 0);
  const location = useLocation();
  const [searchParams, setSearchParams] = useSearchParams();
  const origin = useIncomingOrigin();
  const { data: series, isPending, isError, refetch } = useSeries(titleId);

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [titleId, seasonNumber]);

  if (isPending) {
    return <SeasonSkeleton />;
  }

  if (isError) {
    return (
      <Container className="flex flex-col items-center gap-4 py-16">
        <p className="text-neutral-400">Не удалось загрузить сезон.</p>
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

  const current = series?.seasons.find((item) => item.number === seasonNumber);

  if (!series || !current) {
    return (
      <Container className="flex flex-col items-center gap-4 py-16">
        <h1 className="text-2xl font-bold">Сезон не найден</h1>
        <Link
          to={getSeriesPath(titleId)}
          state={makeOriginState(origin)}
          className="rounded-md bg-neutral-800 px-4 py-2 text-sm hover:bg-neutral-700"
        >
          К сериалу
        </Link>
      </Container>
    );
  }

  const part = parseInteger(searchParams.get("part"), 1) ?? 1;

  const changePart = (nextPart: number) => {
    setSearchParams(nextPart > 1 ? { part: String(nextPart) } : {}, {
      replace: true,
      state: location.state,
    });
  };

  const label = seasonLabel(current.number);
  const facts = [
    seasonCustomName(current.name),
    `${current.episodeCount} ${pluralize(current.episodeCount, ["серия", "серии", "серий"])}`,
  ].filter((item) => item !== null);

  return (
    <>
      <title>{`${series.title}, ${label} — ${SITE_NAME}`}</title>
      <TitleDetails
        title={label}
        originalTitle=""
        subtitle={series.title}
        posterPath={current.posterPath ?? series.posterPath}
        isAdult={series.isAdult}
        voteAverage={null}
        genres={series.genres}
        facts={facts}
        backTo={getSeriesPath(series.titleId)}
        backLabel={series.title}
        backState={makeOriginState(origin)}
      />

      <section aria-labelledby="episodes-title" className="py-8">
        <Container className="space-y-4">
          <h2 id="episodes-title" className="text-2xl font-bold">
            Серии
          </h2>
          <SeasonEpisodes
            key={`${series.titleId}-${current.number}`}
            titleId={series.titleId}
            seasonNumber={current.number}
            part={part}
            origin={origin}
            onPartChange={changePart}
          />
        </Container>
      </section>
    </>
  );
}

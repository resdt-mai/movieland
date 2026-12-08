import { useEffect } from "react";
import { Link, useParams } from "react-router";

import { BackButton } from "../components/back-button";
import { Container } from "../components/container";
import { PlayerSection } from "../components/player-section";
import { EPISODES_PART_SIZE, SITE_NAME } from "../config";
import { useEpisode } from "../hooks/use-episode";
import { useIncomingOrigin } from "../hooks/use-origin";
import { useSeasonEpisodes } from "../hooks/use-season-episodes";
import { useSeries } from "../hooks/use-series";
import { makeOriginState } from "../lib/navigation";
import { seasonLabel } from "../lib/format";
import { getEpisodePath, getSeasonPath, getSeriesPath } from "../lib/routes";
import type { EpisodeListItem } from "../types/series";

const NAV_BASE =
  "inline-flex h-10 items-center rounded-md px-4 text-sm transition-colors";
const NAV_LINK = `${NAV_BASE} bg-neutral-800 hover:bg-neutral-700`;
const NAV_DISABLED = `${NAV_BASE} bg-neutral-900 text-neutral-600`;

function parseNumber(value: string): number | null {
  const parsed = Number(value);
  return value !== "" && Number.isInteger(parsed) && parsed >= 0
    ? parsed
    : null;
}

function NotFound({ titleId }: { titleId: string }) {
  const origin = useIncomingOrigin();

  return (
    <Container className="flex flex-col items-center gap-4 py-16">
      <h1 className="text-2xl font-bold">Серия не найдена</h1>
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

interface EpisodeViewProps {
  titleId: string;
  seasonNumber: number;
  episodeNumber: number;
}

function EpisodeView({
  titleId,
  seasonNumber,
  episodeNumber,
}: EpisodeViewProps) {
  const {
    data: episode,
    isPending,
    isError,
    refetch,
  } = useEpisode(titleId, seasonNumber, episodeNumber);
  const { data: series } = useSeries(titleId);
  const origin = useIncomingOrigin();
  const { data: episodes } = useSeasonEpisodes(titleId, seasonNumber);

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [titleId, seasonNumber, episodeNumber]);

  const index = episodes
    ? episodes.findIndex((item) => item.number === episodeNumber)
    : -1;
  const prev: EpisodeListItem | undefined =
    episodes && index > 0 ? episodes[index - 1] : undefined;
  const next: EpisodeListItem | undefined =
    episodes && index >= 0 ? episodes[index + 1] : undefined;
  const part = index >= 0 ? Math.floor(index / EPISODES_PART_SIZE) + 1 : 1;
  const backPath = getSeasonPath(titleId, seasonNumber, part);

  if (isPending) {
    return (
      <Container className="py-8">
        <div
          aria-busy="true"
          className="aspect-video w-full animate-pulse rounded-xl bg-neutral-900"
        />
      </Container>
    );
  }

  if (isError) {
    return (
      <Container className="flex flex-col items-center gap-4 py-16">
        <p className="text-neutral-400">Не удалось загрузить серию.</p>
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

  if (!episode) {
    return <NotFound titleId={titleId} />;
  }

  const heading =
    seasonNumber === 0
      ? `Спецвыпуски, серия ${episodeNumber}`
      : `${seasonLabel(seasonNumber)}, серия ${episodeNumber}`;
  const seriesTitle = series?.title;
  const fullTitle = seriesTitle ? `${seriesTitle} — ${heading}` : heading;

  return (
    <>
      <title>{`${fullTitle} — ${SITE_NAME}`}</title>

      <Container className="pt-4 compact-landscape:pt-2">
        <BackButton
          to={backPath}
          state={makeOriginState(origin)}
          label={seasonLabel(seasonNumber)}
        />
        <h1 className="mt-4 text-3xl font-bold tracking-tight compact-landscape:mt-2 compact-landscape:text-xl">
          {heading}
        </h1>
        {episode.name && (
          <p className="mt-1 text-lg text-neutral-400 compact-landscape:hidden">
            {episode.name}
          </p>
        )}
      </Container>

      <PlayerSection
        key={`${seasonNumber}-${episodeNumber}`}
        title={fullTitle}
        players={episode.players}
      />

      <Container className="space-y-6 pb-12">
        <nav
          aria-label="Навигация по сериям"
          className="flex flex-wrap items-center justify-between gap-3"
        >
          {prev ? (
            <Link
              to={getEpisodePath(titleId, seasonNumber, prev.number)}
              state={makeOriginState(origin)}
              className={NAV_LINK}
            >
              ← Серия {prev.number}
            </Link>
          ) : (
            <span aria-hidden="true" className={NAV_DISABLED}>
              ← Предыдущая
            </span>
          )}

          <Link
            to={backPath}
            state={makeOriginState(origin)}
            className={NAV_LINK}
          >
            Все серии
          </Link>

          {next ? (
            <Link
              to={getEpisodePath(titleId, seasonNumber, next.number)}
              state={makeOriginState(origin)}
              className={NAV_LINK}
            >
              Серия {next.number} →
            </Link>
          ) : (
            <span aria-hidden="true" className={NAV_DISABLED}>
              Следующая →
            </span>
          )}
        </nav>

        {episode.overview && (
          <p className="max-w-3xl text-base leading-relaxed text-neutral-200">
            {episode.overview}
          </p>
        )}
      </Container>
    </>
  );
}

export function EpisodePage() {
  const { titleId = "", season = "", episode = "" } = useParams();
  const seasonNumber = parseNumber(season);
  const episodeNumber = parseNumber(episode);

  if (seasonNumber === null || episodeNumber === null) {
    return <NotFound titleId={titleId} />;
  }

  return (
    <EpisodeView
      key={`${titleId}-${seasonNumber}-${episodeNumber}`}
      titleId={titleId}
      seasonNumber={seasonNumber}
      episodeNumber={episodeNumber}
    />
  );
}

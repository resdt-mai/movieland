import { Link } from "react-router";

import { STILL_SIZES } from "../config";
import { useInView } from "../hooks/use-in-view";
import { useSeasonEpisodes } from "../hooks/use-season-episodes";
import { formatRuntime, pluralize, seasonLabel } from "../lib/format";
import { makeOriginState } from "../lib/navigation";
import type { Origin } from "../lib/navigation";
import { getStillUrl } from "../lib/poster";
import { getEpisodePath, getSeasonPath } from "../lib/routes";
import type { EpisodeListItem, SeasonSummary } from "../types/series";
import { Container } from "./container";
import { PosterImage } from "./poster-image";
import { EPISODE_ARROW_TOP, EPISODE_ITEM_CLASS, Shelf } from "./shelf";

const EPISODES_PER_SHELF = 20;

interface EpisodeTileProps {
  episode: EpisodeListItem;
  to: string;
  origin: Origin | undefined;
}

function EpisodeTile({ episode, to, origin }: EpisodeTileProps) {
  const stillUrl = getStillUrl(episode.stillPath, STILL_SIZES.detail);

  return (
    <Link
      to={to}
      state={makeOriginState(origin)}
      className="group flex h-full flex-col overflow-hidden rounded-2xl bg-neutral-900 ring-1 ring-white/10 transition-colors"
    >
      <div className="relative aspect-video shrink-0 overflow-hidden bg-neutral-800">
        <PosterImage
          src={stillUrl}
          fallback={
            <div className="flex size-full items-center justify-center bg-linear-to-br from-neutral-800 to-neutral-900 text-neutral-600"></div>
          }
          className="size-full object-cover"
        />
      </div>

      <div className="flex flex-1 flex-col gap-1 p-3">
        <p className="text-[11px] font-medium tracking-wide text-neutral-400 uppercase">
          Серия {episode.number}
        </p>
        <h3 className="line-clamp-1 text-sm font-semibold text-neutral-100">
          {episode.name ?? `Серия ${episode.number}`}
        </h3>
        {episode.overview && (
          <p className="line-clamp-3 text-xs leading-snug text-neutral-400">
            {episode.overview}
          </p>
        )}
        {episode.runtime ? (
          <p className="mt-auto pt-1 text-xs text-neutral-400">
            {formatRuntime(episode.runtime)}
          </p>
        ) : null}
      </div>
    </Link>
  );
}

interface SeasonShelfProps {
  titleId: string;
  season: SeasonSummary;
  origin: Origin | undefined;
}

function SeasonShelf({ titleId, season, origin }: SeasonShelfProps) {
  const [setRef, seen] = useInView<HTMLDivElement>();
  const { data, isPending, isError, refetch } = useSeasonEpisodes(
    titleId,
    seen ? season.number : null,
  );

  const seasonPath = getSeasonPath(titleId, season.number);
  const visible = data?.slice(0, EPISODES_PER_SHELF) ?? [];
  const hiddenCount = (data?.length ?? 0) - visible.length;

  let fallback;
  if (isError) {
    fallback = (
      <div className="flex items-center gap-4 py-6">
        <p className="text-neutral-400">Не удалось загрузить серии.</p>
        <button
          type="button"
          onClick={() => void refetch()}
          className="rounded-md bg-neutral-800 px-4 py-2 text-sm hover:bg-neutral-700"
        >
          Повторить
        </button>
      </div>
    );
  } else if (data && data.length === 0) {
    fallback = (
      <p className="py-6 text-neutral-400">
        В этом сезоне пока нет доступных серий.
      </p>
    );
  }

  return (
    <div ref={setRef}>
      <Shelf
        id={`season-${season.number}-title`}
        title={seasonLabel(season.number)}
        href={seasonPath}
        linkState={makeOriginState(origin) ?? null}
        busy={isPending}
        className="py-4"
        arrowTop={EPISODE_ARROW_TOP}
        fallback={fallback}
      >
        {isPending &&
          Array.from({ length: 4 }, (_, index) => (
            <li key={index} className={EPISODE_ITEM_CLASS}>
              <div className="h-60 animate-pulse rounded-2xl bg-neutral-800" />
            </li>
          ))}

        {visible.map((episode) => (
          <li key={episode.number} className={EPISODE_ITEM_CLASS}>
            <EpisodeTile
              episode={episode}
              to={getEpisodePath(titleId, season.number, episode.number)}
              origin={origin}
            />
          </li>
        ))}

        {hiddenCount > 0 && (
          <li className={EPISODE_ITEM_CLASS}>
            <Link
              to={seasonPath}
              state={makeOriginState(origin)}
              className="flex h-full min-h-60 items-center justify-center rounded-2xl bg-neutral-900 p-4 text-center text-sm font-semibold text-neutral-200 ring-1 ring-white/10 transition-colors hover:bg-neutral-800/80"
            >
              Все {data?.length}{" "}
              {pluralize(data?.length ?? 0, ["серия", "серии", "серий"])} ›
            </Link>
          </li>
        )}
      </Shelf>
    </div>
  );
}

interface SeasonsShelfProps {
  titleId: string;
  seasons: SeasonSummary[];
  origin: Origin | undefined;
}

export function SeasonsShelf({ titleId, seasons, origin }: SeasonsShelfProps) {
  if (seasons.length === 0) {
    return (
      <Container className="py-8">
        <p className="text-center text-neutral-400">
          Для этого сериала пока нет доступных серий.
        </p>
      </Container>
    );
  }

  return (
    <div className="py-4">
      {seasons.map((season) => (
        <SeasonShelf
          key={season.number}
          titleId={titleId}
          season={season}
          origin={origin}
        />
      ))}
    </div>
  );
}

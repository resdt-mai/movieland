import { useEffect, useRef } from "react";
import { Link, useNavigate } from "react-router";

import { EPISODES_PART_SIZE, STILL_SIZES } from "../config";
import { useSeasonEpisodes } from "../hooks/use-season-episodes";
import { formatDate, formatRuntime } from "../lib/format";
import { makeOriginState } from "../lib/navigation";
import type { Origin } from "../lib/navigation";
import { getStillUrl } from "../lib/poster";
import { getEpisodePath } from "../lib/routes";
import type { EpisodeListItem } from "../types/series";
import { CornerNumber } from "./corner-number";
import { PosterImage } from "./poster-image";

const PILL_BASE =
  "inline-flex shrink-0 items-center justify-center rounded-full transition-colors";
const PILL_IDLE = "bg-neutral-800 hover:bg-neutral-700";
const PILL_ACTIVE = "bg-white font-semibold text-black";
const SIZE_NORMAL = "h-10 min-w-10 px-4 text-sm";
const SIZE_SMALL = "h-8 min-w-8 px-3.5 text-xs";

function partLabel(items: EpisodeListItem[]): string {
  const first = items[0].number;
  const last = items[items.length - 1].number;
  return first === last ? String(first) : `${first}–${last}`;
}

interface PillItem {
  key: number;
  label: string;
  active: boolean;
}

interface PillRowProps {
  ariaLabel: string;
  items: PillItem[];
  onSelect: (key: number) => void;
}

function PillRow({ ariaLabel, items, onSelect }: PillRowProps) {
  const ref = useRef<HTMLElement>(null);
  const activeKey = items.find((item) => item.active)?.key;

  useEffect(() => {
    const container = ref.current;
    const active = container?.querySelector<HTMLElement>(
      '[aria-current="true"]',
    );
    if (!container || !active) {
      return;
    }
    container.scrollTo({
      left:
        active.offsetLeft - (container.clientWidth - active.offsetWidth) / 2,
    });
  }, [activeKey]);

  return (
    <nav
      ref={ref}
      aria-label={ariaLabel}
      className="relative flex scrollbar-none gap-2 overflow-x-auto md:flex-wrap md:overflow-visible [&::-webkit-scrollbar]:hidden"
    >
      {items.map((item) => (
        <button
          key={item.key}
          type="button"
          aria-current={item.active ? "true" : undefined}
          onClick={() => onSelect(item.key)}
          className={`${PILL_BASE} ${SIZE_SMALL} ${
            item.active ? PILL_ACTIVE : PILL_IDLE
          }`}
        >
          {item.label}
        </button>
      ))}
    </nav>
  );
}

function PlayIcon({ className }: { className: string }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="currentColor"
      aria-hidden="true"
      className={className}
    >
      <path d="M8 5.5v13a1 1 0 0 0 1.5.86l10.5-6.5a1 1 0 0 0 0-1.72L9.5 4.64A1 1 0 0 0 8 5.5z" />
    </svg>
  );
}

interface EpisodeCardProps {
  episode: EpisodeListItem;
  to: string;
  origin: Origin | undefined;
}

function EpisodeCard({ episode, to, origin }: EpisodeCardProps) {
  const stillUrl = getStillUrl(episode.stillPath, STILL_SIZES.detail);
  const meta = [
    episode.airDate ? formatDate(episode.airDate) : null,
    episode.runtime ? formatRuntime(episode.runtime) : null,
  ]
    .filter((item) => item !== null)
    .join(" · ");

  return (
    <Link to={to} state={makeOriginState(origin)} className="group block">
      <div className="relative aspect-video overflow-hidden rounded-xl bg-neutral-800 ring-1 ring-white/10">
        <PosterImage
          src={stillUrl}
          fallback={
            <div className="flex size-full items-center justify-center bg-linear-to-br from-neutral-800 to-neutral-900 text-neutral-600">
              <PlayIcon className="size-8" />
            </div>
          }
          className="size-full object-cover"
        />
        <div
          aria-hidden="true"
          className="absolute inset-0 flex items-center justify-center bg-black/30 opacity-0 transition-opacity duration-200 group-hover:opacity-100"
        >
          <PlayIcon className="size-10 text-white drop-shadow-lg" />
        </div>
        <CornerNumber value={episode.number} size="still" />
      </div>
      <h3 className="mt-2 line-clamp-2 text-sm font-medium text-neutral-100">
        {episode.name ?? `Серия ${episode.number}`}
      </h3>
      {meta && <p className="mt-0.5 text-xs text-neutral-400">{meta}</p>}
    </Link>
  );
}

interface SeasonEpisodesProps {
  titleId: string;
  seasonNumber: number;
  part: number;
  origin: Origin | undefined;
  onPartChange: (part: number) => void;
}

export function SeasonEpisodes({
  titleId,
  seasonNumber,
  part,
  origin,
  onPartChange,
}: SeasonEpisodesProps) {
  const navigate = useNavigate();
  const gridRef = useRef<HTMLDivElement>(null);
  const { data, isPending, isError, refetch } = useSeasonEpisodes(
    titleId,
    seasonNumber,
  );

  if (isPending) {
    return (
      <div
        aria-busy="true"
        className="grid grid-cols-2 gap-x-3 gap-y-5 sm:grid-cols-3 sm:gap-x-4 lg:grid-cols-4"
      >
        {Array.from({ length: 8 }, (_, index) => (
          <div
            key={index}
            className="aspect-video animate-pulse rounded-xl bg-neutral-800"
          />
        ))}
      </div>
    );
  }

  if (isError) {
    return (
      <div className="flex flex-col items-center gap-4 py-8">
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
  }

  if (data.length === 0) {
    return (
      <p className="py-8 text-center text-neutral-400">
        В этом сезоне пока нет доступных серий.
      </p>
    );
  }

  const partsCount = Math.ceil(data.length / EPISODES_PART_SIZE);
  const currentPart = Math.min(Math.max(part, 1), partsCount);
  const start = (currentPart - 1) * EPISODES_PART_SIZE;
  const visible = data.slice(start, start + EPISODES_PART_SIZE);

  const parts = Array.from({ length: partsCount }, (_, index) => {
    const items = data.slice(
      index * EPISODES_PART_SIZE,
      (index + 1) * EPISODES_PART_SIZE,
    );
    return { number: index + 1, label: partLabel(items) };
  });

  const openEpisode = (episodeNumber: number) => {
    void navigate(getEpisodePath(titleId, seasonNumber, episodeNumber), {
      state: makeOriginState(origin),
    });
  };

  const goToPart = (target: number) => {
    onPartChange(target);
    gridRef.current?.scrollIntoView({ block: "start" });
  };

  const prevPart = currentPart > 1 ? parts[currentPart - 2] : null;
  const nextPart = currentPart < partsCount ? parts[currentPart] : null;

  return (
    <div className="space-y-4">
      {partsCount > 1 && (
        <div className="space-y-3">
          <PillRow
            ariaLabel="Диапазоны серий"
            items={parts.map((item) => ({
              key: item.number,
              label: item.label,
              active: item.number === currentPart,
            }))}
            onSelect={onPartChange}
          />
          <div className="relative w-full sm:w-80">
            <select
              aria-label="Перейти к серии"
              value=""
              onChange={(event) => openEpisode(Number(event.target.value))}
              className="h-11 w-full cursor-pointer appearance-none rounded-full bg-neutral-800 pr-11 pl-5 text-sm text-white [color-scheme:dark] ring-1 ring-white/10 transition-colors outline-none hover:bg-neutral-700 focus-visible:ring-2 focus-visible:ring-white/50"
            >
              <option value="" disabled>
                Перейти к серии…
              </option>
              {data.map((episode) => (
                <option key={episode.number} value={episode.number}>
                  {episode.number}. {episode.name ?? `Серия ${episode.number}`}
                </option>
              ))}
            </select>
            <svg
              viewBox="0 0 20 12"
              fill="none"
              stroke="currentColor"
              strokeWidth={2.5}
              strokeLinecap="round"
              strokeLinejoin="round"
              aria-hidden="true"
              className="pointer-events-none absolute top-1/2 right-4 h-3 w-5 -translate-y-1/2 text-neutral-400"
            >
              <path d="M3 2.5l7 7 7-7" />
            </svg>
          </div>
        </div>
      )}

      <div
        ref={gridRef}
        className="grid scroll-mt-20 grid-cols-2 gap-x-3 gap-y-5 sm:grid-cols-3 sm:gap-x-4 lg:grid-cols-4"
      >
        {visible.map((episode) => (
          <EpisodeCard
            key={episode.number}
            episode={episode}
            to={getEpisodePath(titleId, seasonNumber, episode.number)}
            origin={origin}
          />
        ))}
      </div>

      {partsCount > 1 && (
        <div className="flex items-center justify-between gap-3 pt-2">
          {prevPart ? (
            <button
              type="button"
              onClick={() => goToPart(currentPart - 1)}
              className={`${PILL_BASE} ${SIZE_NORMAL} ${PILL_IDLE}`}
            >
              ‹ {prevPart.label}
            </button>
          ) : (
            <span />
          )}
          {nextPart ? (
            <button
              type="button"
              onClick={() => goToPart(currentPart + 1)}
              className={`${PILL_BASE} ${SIZE_NORMAL} ${PILL_IDLE}`}
            >
              {nextPart.label} ›
            </button>
          ) : (
            <span />
          )}
        </div>
      )}
    </div>
  );
}

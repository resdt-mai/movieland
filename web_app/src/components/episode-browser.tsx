import { useState } from "react";
import type { FormEvent } from "react";
import { Link, useNavigate, useSearchParams } from "react-router";

import { EPISODES_PART_SIZE, STILL_SIZES } from "../config";
import { useSeasonEpisodes } from "../hooks/use-season-episodes";
import { formatDate, formatRuntime } from "../lib/format";
import { getStillUrl } from "../lib/poster";
import { getEpisodePath } from "../lib/routes";
import type { EpisodeListItem, SeasonSummary } from "../types/series";
import { Container } from "./container";
import { PosterImage } from "./poster-image";

const PILL =
  "inline-flex h-10 min-w-10 items-center justify-center rounded-md px-3 text-sm transition-colors";
const PILL_IDLE = `${PILL} bg-neutral-800 hover:bg-neutral-700`;
const PILL_ACTIVE = `${PILL} bg-white font-semibold text-black`;

const SELECT_THRESHOLD = 8;

function seasonLabel(season: SeasonSummary): string {
  return season.number === 0 ? "Спецвыпуски" : `Сезон ${season.number}`;
}

function parseInteger(value: string | null, min: number): number | null {
  if (value === null) {
    return null;
  }
  const parsed = Number(value);
  return Number.isInteger(parsed) && parsed >= min ? parsed : null;
}

function partLabel(items: EpisodeListItem[]): string {
  const first = items[0].number;
  const last = items[items.length - 1].number;
  return first === last ? String(first) : `${first}–${last}`;
}

interface SeasonEpisodesProps {
  titleId: string;
  seasonNumber: number;
  part: number;
  onPartChange: (part: number) => void;
}

function SeasonEpisodes({
  titleId,
  seasonNumber,
  part,
  onPartChange,
}: SeasonEpisodesProps) {
  const navigate = useNavigate();
  const { data, isPending, isError, refetch } = useSeasonEpisodes(
    titleId,
    seasonNumber,
  );
  const [jumpValue, setJumpValue] = useState("");
  const [jumpError, setJumpError] = useState<string | null>(null);

  if (isPending) {
    return (
      <ul
        aria-busy="true"
        className="divide-y divide-white/5 overflow-hidden rounded-2xl bg-neutral-900/70 ring-1 ring-white/10"
      >
        {Array.from({ length: 6 }, (_, index) => (
          <li key={index} className="flex items-center gap-4 px-4 py-3">
            <div className="aspect-video w-28 animate-pulse rounded bg-neutral-800 sm:w-36" />
            <div className="h-4 w-1/3 animate-pulse rounded bg-neutral-800" />
          </li>
        ))}
      </ul>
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

  const parts = Array.from({ length: partsCount }, (_, index) => ({
    number: index + 1,
    label: partLabel(
      data.slice(index * EPISODES_PART_SIZE, (index + 1) * EPISODES_PART_SIZE),
    ),
  }));

  const handleJump = (event: FormEvent) => {
    event.preventDefault();
    const target = Number(jumpValue);

    if (jumpValue.trim() === "" || !Number.isInteger(target) || target < 0) {
      setJumpError("Введите номер серии");
      return;
    }
    if (!data.some((episode) => episode.number === target)) {
      setJumpError(`Серии №${target} нет в этом сезоне`);
      return;
    }
    void navigate(getEpisodePath(titleId, seasonNumber, target));
  };

  return (
    <div className="space-y-4">
      {partsCount > 1 && (
        <>
          <form
            onSubmit={handleJump}
            className="flex flex-wrap items-center gap-2"
          >
            <label
              htmlFor="jump-to-episode"
              className="text-sm text-neutral-400"
            >
              Перейти к серии №
            </label>
            <input
              id="jump-to-episode"
              type="number"
              inputMode="numeric"
              min={0}
              value={jumpValue}
              onChange={(event) => {
                setJumpValue(event.target.value);
                setJumpError(null);
              }}
              className="h-10 w-24 rounded-md bg-neutral-800 px-3 text-sm text-white outline-none focus:ring-2 focus:ring-white/50"
            />
            <button type="submit" className={PILL_IDLE}>
              Открыть
            </button>
            {jumpError && (
              <span role="alert" className="text-sm text-red-400">
                {jumpError}
              </span>
            )}
          </form>

          <nav aria-label="Диапазоны серий" className="flex flex-wrap gap-1.5">
            {parts.map((item) => (
              <button
                key={item.number}
                type="button"
                aria-current={item.number === currentPart ? "true" : undefined}
                onClick={() => onPartChange(item.number)}
                className={
                  item.number === currentPart ? PILL_ACTIVE : PILL_IDLE
                }
              >
                {item.label}
              </button>
            ))}
          </nav>
        </>
      )}

      <ol className="divide-y divide-white/5 overflow-hidden rounded-2xl bg-neutral-900/70 ring-1 ring-white/10">
        {visible.map((episode) => {
          const meta = [
            episode.airDate ? formatDate(episode.airDate) : null,
            episode.runtime ? formatRuntime(episode.runtime) : null,
          ]
            .filter((item) => item !== null)
            .join(" · ");

          return (
            <li key={episode.number}>
              <Link
                to={getEpisodePath(titleId, seasonNumber, episode.number)}
                className="group flex items-center gap-4 px-4 py-3 transition-colors hover:bg-white/5"
              >
                <div className="aspect-video w-28 shrink-0 overflow-hidden rounded bg-neutral-800 sm:w-36">
                  <PosterImage
                    src={getStillUrl(episode.stillPath, STILL_SIZES.thumb)}
                    fallback={null}
                    className="size-full object-cover"
                  />
                </div>
                <div className="min-w-0 flex-1">
                  <h3 className="truncate text-base font-medium text-neutral-100">
                    {episode.name
                      ? `${episode.number}. ${episode.name}`
                      : `Серия ${episode.number}`}
                  </h3>
                  {meta && (
                    <p className="mt-0.5 truncate text-sm text-neutral-400">
                      {meta}
                    </p>
                  )}
                </div>
              </Link>
            </li>
          );
        })}
      </ol>
    </div>
  );
}

interface EpisodeBrowserProps {
  titleId: string;
  seasons: SeasonSummary[];
}

export function EpisodeBrowser({ titleId, seasons }: EpisodeBrowserProps) {
  const [searchParams, setSearchParams] = useSearchParams();

  if (seasons.length === 0) {
    return (
      <Container className="py-8">
        <p className="text-center text-neutral-400">
          Для этого сериала пока нет доступных серий.
        </p>
      </Container>
    );
  }

  const requestedSeason = parseInteger(searchParams.get("season"), 0);
  const season =
    seasons.find((item) => item.number === requestedSeason) ??
    seasons.find((item) => item.number > 0) ??
    seasons[0];
  const part = parseInteger(searchParams.get("part"), 1) ?? 1;

  const update = (seasonNumber: number, nextPart: number) => {
    const next = new URLSearchParams();
    next.set("season", String(seasonNumber));
    if (nextPart > 1) {
      next.set("part", String(nextPart));
    }
    setSearchParams(next, { replace: true });
  };

  return (
    <section aria-labelledby="episodes-title" className="py-8">
      <Container className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 id="episodes-title" className="text-2xl font-bold">
            Серии
          </h2>

          {seasons.length > 1 &&
            (seasons.length > SELECT_THRESHOLD ? (
              <select
                aria-label="Сезон"
                value={season.number}
                onChange={(event) => update(Number(event.target.value), 1)}
                className="h-10 rounded-md bg-neutral-800 px-3 text-sm text-white outline-none focus:ring-2 focus:ring-white/50"
              >
                {seasons.map((item) => (
                  <option key={item.number} value={item.number}>
                    {seasonLabel(item)} · {item.episodeCount} сер.
                  </option>
                ))}
              </select>
            ) : (
              <nav aria-label="Сезоны" className="flex flex-wrap gap-1.5">
                {seasons.map((item) => (
                  <button
                    key={item.number}
                    type="button"
                    aria-current={
                      item.number === season.number ? "true" : undefined
                    }
                    onClick={() => update(item.number, 1)}
                    className={
                      item.number === season.number ? PILL_ACTIVE : PILL_IDLE
                    }
                  >
                    {seasonLabel(item)}
                  </button>
                ))}
              </nav>
            ))}
        </div>

        <SeasonEpisodes
          key={season.number}
          titleId={titleId}
          seasonNumber={season.number}
          part={part}
          onPartChange={(nextPart) => update(season.number, nextPart)}
        />
      </Container>
    </section>
  );
}

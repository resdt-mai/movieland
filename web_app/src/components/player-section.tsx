import { useId, useState } from "react";

import type { Player } from "../types/title";
import { Container } from "./container";

interface PlayerSectionProps {
  title: string;
  players: Player[];
}

function CheckIcon() {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={2.5}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className="size-4 shrink-0"
    >
      <path d="M5 13l4 4L19 7" />
    </svg>
  );
}

export function PlayerSection({ title, players }: PlayerSectionProps) {
  const [selectedIndex, setSelectedIndex] = useState(0);
  const groupName = useId();
  const labelId = useId();

  const selected = players[selectedIndex];
  const hasChoice = players.length > 1;

  return (
    <section
      aria-labelledby="player-title"
      className="py-8 compact-landscape:py-3"
    >
      <Container>
        <div
          className={`mx-auto max-w-(--player-max) [--player-max:calc((100svh-10rem)*16/9)] compact-landscape:[--player-max:calc((100svh-5rem)*16/9)] ${
            hasChoice
              ? "lg:max-w-[calc(var(--player-max)+21rem)] compact-landscape:max-w-[calc(var(--player-max)+14rem)]"
              : ""
          }`}
        >
          <h2
            id="player-title"
            className="mb-4 text-2xl font-bold compact-landscape:sr-only"
          >
            Смотреть онлайн
          </h2>

          {!selected ? (
            <div className="flex aspect-video w-full items-center justify-center rounded-xl bg-neutral-900 px-4 text-center text-neutral-500">
              Для этого видео пока нет доступных плееров.
            </div>
          ) : (
            <div
              className={`grid gap-4 ${
                hasChoice
                  ? "lg:grid-cols-[minmax(0,1fr)_20rem] compact-landscape:grid-cols-[minmax(0,1fr)_13rem]"
                  : ""
              }`}
            >
              <div className="relative aspect-video overflow-hidden rounded-xl bg-black ring-1 ring-white/10">
                <iframe
                  key={selected.iframeUrl}
                  src={selected.iframeUrl}
                  title={`${title} — ${selected.title}`}
                  allow="autoplay; fullscreen; picture-in-picture; encrypted-media"
                  sandbox="allow-scripts allow-same-origin allow-forms allow-presentation"
                  allowFullScreen
                  loading="lazy"
                  className="absolute inset-0 size-full border-0"
                />
              </div>

              {hasChoice ? (
                <div className="relative rounded-xl bg-neutral-900 ring-1 ring-white/10">
                  <div
                    role="radiogroup"
                    aria-labelledby={labelId}
                    className="flex max-h-80 flex-col lg:absolute lg:inset-0 lg:max-h-none compact-landscape:absolute compact-landscape:inset-0 compact-landscape:max-h-none"
                  >
                    <h3
                      id={labelId}
                      className="shrink-0 border-b border-white/10 px-4 py-3 text-sm font-semibold compact-landscape:py-2"
                    >
                      Озвучка{" "}
                      <span className="font-normal text-neutral-500">
                        {players.length}
                      </span>
                    </h3>
                    <div className="min-h-0 flex-1 space-y-1 overflow-y-auto p-2">
                      {players.map((player, index) => (
                        <label
                          key={player.iframeUrl}
                          className="relative flex cursor-pointer items-center justify-between gap-3 rounded-lg px-4 py-3 text-sm transition-colors hover:bg-white/5 has-checked:bg-white/10 has-focus-visible:ring-2 has-focus-visible:ring-white/60 compact-landscape:py-2"
                        >
                          <input
                            type="radio"
                            name={groupName}
                            checked={index === selectedIndex}
                            onChange={() => setSelectedIndex(index)}
                            className="sr-only"
                          />
                          <span className="truncate">{player.title}</span>
                          {index === selectedIndex && <CheckIcon />}
                        </label>
                      ))}
                    </div>
                  </div>
                </div>
              ) : (
                <p className="text-sm text-neutral-400">
                  Озвучка: {selected.title}
                </p>
              )}
            </div>
          )}
        </div>
      </Container>
    </section>
  );
}

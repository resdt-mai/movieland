import type { QueryClient } from "@tanstack/react-query";

import { TOP_TITLES_COUNT } from "../config";
import type { Series } from "../types/series";
import type { Genre } from "../types/title";
import { capitalize, seasonLabel } from "./format";

export interface OriginState {
  from?: string;
  fromLabel?: string;
}

export interface Origin {
  path: string;
  label: string;
}

const DEFAULT_LABEL = "Назад";

function isInternalPath(value: unknown): value is string {
  return (
    typeof value === "string" &&
    value.startsWith("/") &&
    !value.startsWith("//")
  );
}

export function readOrigin(state: unknown): Origin | undefined {
  if (
    typeof state !== "object" ||
    state === null ||
    !("from" in state) ||
    !isInternalPath(state.from)
  ) {
    return undefined;
  }

  const label =
    "fromLabel" in state &&
    typeof state.fromLabel === "string" &&
    state.fromLabel !== ""
      ? state.fromLabel
      : DEFAULT_LABEL;

  return { path: state.from, label };
}

export function makeOriginState(
  origin: Origin | undefined,
): OriginState | undefined {
  return origin ? { from: origin.path, fromLabel: origin.label } : undefined;
}

function safeDecode(value: string): string {
  try {
    return decodeURIComponent(value);
  } catch {
    return value;
  }
}

export function getPageLabel(
  pathname: string,
  queryClient: QueryClient,
): string {
  if (pathname === "/") {
    return "Главная";
  }
  if (pathname === "/movies") {
    return "Каталог";
  }
  if (pathname === "/top") {
    return `Топ-${TOP_TITLES_COUNT}`;
  }
  if (pathname === "/search") {
    return "Поиск";
  }

  const genre = /^\/genres\/([^/]+)$/.exec(pathname);
  if (genre) {
    const id = safeDecode(genre[1]);
    const genres = queryClient.getQueryData<Genre[]>(["genres"]);
    const found = genres?.find((item) => item.id === id);
    return found ? capitalize(found.name) : "Жанр";
  }

  const season = /^\/series\/([^/]+)\/seasons\/(\d+)$/.exec(pathname);
  if (season) {
    return seasonLabel(Number(season[2]));
  }

  const series = /^\/series\/([^/]+)$/.exec(pathname);
  if (series) {
    const cached = queryClient.getQueryData<Series | null>([
      "series",
      safeDecode(series[1]),
    ]);
    return cached?.title ?? "Сериал";
  }

  return DEFAULT_LABEL;
}

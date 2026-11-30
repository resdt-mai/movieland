import type { Player } from "../types/movie";

const DEFAULT_PLAYER_TITLE = "Основной плеер";

export interface PlayerDto {
  translation_title: string | null;
  iframe_url: string;
}

const playerCollator = new Intl.Collator("ru", {
  sensitivity: "base",
  numeric: true,
});

function normalizeIframeUrl(url: string): string {
  return url.startsWith("//") ? `https:${url}` : url;
}

export function toPlayers(dtos: PlayerDto[]): Player[] {
  return dtos
    .map((dto) => ({
      title: dto.translation_title ?? DEFAULT_PLAYER_TITLE,
      iframeUrl: normalizeIframeUrl(dto.iframe_url),
    }))
    .sort((a, b) => playerCollator.compare(a.title, b.title));
}

import { Link } from "react-router";

import { POSTER_SIZES } from "../config";
import { useCurrentOrigin } from "../hooks/use-origin";
import { CARD_RADIUS_CLASS } from "../lib/grid";

import { getPosterUrl } from "../lib/poster";
import { getTitlePath } from "../lib/routes";
import { CornerNumber } from "./corner-number";
import { PosterImage } from "./poster-image";
import type { TitleCard as TitleCardData } from "../types/title";

interface TitleCardProps {
  card: TitleCardData;
  rank?: number;
}

export function TitleCard({ card, rank }: TitleCardProps) {
  const origin = useCurrentOrigin();
  const posterUrl = getPosterUrl(card.posterPath, POSTER_SIZES.card);

  return (
    <Link
      to={getTitlePath(card.titleType, card.titleId)}
      state={origin}
      className="group relative block"
    >
      <div
        className={`relative aspect-2/3 overflow-hidden bg-neutral-800 ${CARD_RADIUS_CLASS}`}
      >
        <PosterImage
          src={posterUrl}
          fallback={
            <div className="flex h-full items-center justify-center p-3 text-center text-sm text-neutral-400">
              Постера нет
            </div>
          }
          className="h-full w-full object-cover"
        />
        {rank !== undefined && <CornerNumber value={rank} size="poster" />}
      </div>
      <h2 className="mt-1.5 line-clamp-2 text-xs font-medium text-neutral-100 sm:mt-2 sm:text-sm">
        {rank !== undefined && <span className="sr-only">Место {rank}. </span>}
        {card.title}
      </h2>
      {card.year !== null && (
        <p className="mt-0.5 text-[11px] text-neutral-400 sm:text-xs">
          {card.year}
        </p>
      )}
    </Link>
  );
}

import { Link } from "react-router";

import { POSTER_SIZES } from "../config";
import { useCurrentOrigin } from "../hooks/use-origin";
import { CARD_RADIUS_CLASS } from "../lib/grid";

import { getPosterUrl } from "../lib/poster";
import { getTitlePath } from "../lib/routes";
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
          className="h-full w-full object-cover transition-transform duration-200 group-hover:scale-105"
        />
        {rank !== undefined && (
          <>
            <div
              aria-hidden="true"
              className="absolute inset-x-0 bottom-0 h-1/3 bg-linear-to-t from-black/80 to-transparent"
            />
            <span
              aria-hidden="true"
              className="absolute top-1 left-2 text-6xl leading-none font-black text-white drop-shadow-lg"
            >
              {rank}
            </span>
          </>
        )}
      </div>
      <h2 className="mt-2 line-clamp-2 text-sm font-medium text-neutral-100">
        {rank !== undefined && <span className="sr-only">Место {rank}. </span>}
        {card.title}
      </h2>
      {card.year !== null && (
        <p className="mt-0.5 text-xs text-neutral-400">{card.year}</p>
      )}
    </Link>
  );
}

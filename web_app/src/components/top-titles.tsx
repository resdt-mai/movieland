import { TOP_TITLES_COUNT } from "../config";
import { CARD_RADIUS_CLASS } from "../lib/grid";
import { TOP_PATH } from "../lib/routes";
import { useTopTitles } from "../hooks/use-top-titles";
import { Shelf, SHELF_ITEM_CLASS } from "./shelf";
import { TitleCard } from "./title-card";

export function TopTitles() {
  const { data, isPending, isError, refetch } = useTopTitles();

  return (
    <Shelf
      id="top-titles-title"
      title={`Топ-${TOP_TITLES_COUNT}`}
      href={TOP_PATH}
      busy={isPending}
      fallback={
        isError ? (
          <div className="flex items-center gap-4 py-8">
            <p className="text-neutral-400">Не удалось загрузить подборку.</p>
            <button
              type="button"
              onClick={() => void refetch()}
              className="rounded-md bg-neutral-800 px-4 py-2 text-sm hover:bg-neutral-700"
            >
              Повторить
            </button>
          </div>
        ) : undefined
      }
    >
      {isPending &&
        Array.from({ length: TOP_TITLES_COUNT }, (_, index) => (
          <li key={index} className={SHELF_ITEM_CLASS}>
            <div
              className={`aspect-2/3 animate-pulse bg-neutral-800 ${CARD_RADIUS_CLASS}`}
            />
          </li>
        ))}

      {data?.map((card, index) => (
        <li key={card.titleId} className={SHELF_ITEM_CLASS}>
          <TitleCard card={card} rank={index + 1} />
        </li>
      ))}
    </Shelf>
  );
}

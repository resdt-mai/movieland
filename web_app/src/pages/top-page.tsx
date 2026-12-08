import { useEffect } from "react";

import { BackButton } from "../components/back-button";
import { Container } from "../components/container";
import { TitleCard } from "../components/title-card";
import { TOP_TITLES_COUNT } from "../config";
import { useIncomingOrigin } from "../hooks/use-origin";
import { useTopTitles } from "../hooks/use-top-titles";
import { CARD_RADIUS_CLASS, TITLE_GRID_CLASS } from "../lib/grid";

export function TopPage() {
  const { data, isPending, isError, refetch } = useTopTitles();
  const origin = useIncomingOrigin();

  useEffect(() => {
    window.scrollTo(0, 0);
  }, []);

  return (
    <Container className="py-8">
      <div className="mb-4">
        <BackButton
          to={origin?.path ?? "/"}
          label={origin?.label ?? "Главная"}
        />
      </div>
      <h1 className="mb-6 text-3xl font-bold">Топ-{TOP_TITLES_COUNT}</h1>

      {isPending && (
        <div className={TITLE_GRID_CLASS} aria-busy="true">
          {Array.from({ length: TOP_TITLES_COUNT }, (_, index) => (
            <div
              key={index}
              className={`aspect-2/3 animate-pulse bg-neutral-800 ${CARD_RADIUS_CLASS}`}
            />
          ))}
        </div>
      )}

      {isError && (
        <div className="flex flex-col items-center gap-4 py-16">
          <p className="text-neutral-400">Не удалось загрузить подборку.</p>
          <button
            type="button"
            onClick={() => void refetch()}
            className="rounded-md bg-neutral-800 px-4 py-2 text-sm hover:bg-neutral-700"
          >
            Повторить
          </button>
        </div>
      )}

      {data && (
        <div className={TITLE_GRID_CLASS}>
          {data.map((card, index) => (
            <TitleCard key={card.titleId} card={card} rank={index + 1} />
          ))}
        </div>
      )}
    </Container>
  );
}

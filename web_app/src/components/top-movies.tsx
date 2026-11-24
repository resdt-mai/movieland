import { useRef } from "react";

import { TOP_MOVIES_COUNT } from "../config";
import { CARD_RADIUS_CLASS } from "../lib/grid";
import { useTopMovies } from "../hooks/use-top-movies";
import { ArrowButton } from "./arrow-button";
import { Container } from "./container";
import { MovieCard } from "./movie-card";

const LIST_CLASS =
  "flex snap-x snap-mandatory gap-4 overflow-x-auto pb-4 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden";
const ITEM_CLASS = "w-36 shrink-0 snap-start sm:w-44";

export function TopMovies() {
  const { data, isPending, isError, refetch } = useTopMovies();
  const listRef = useRef<HTMLUListElement>(null);

  const scrollByPage = (direction: 1 | -1) => {
    const list = listRef.current;
    if (!list) {
      return;
    }
    list.scrollBy({
      left: direction * list.clientWidth * 0.8,
      behavior: "smooth",
    });
  };

  return (
    <section aria-labelledby="top-movies-title" className="py-8">
      <Container>
        <div className="mb-4 flex items-center justify-between">
          <h2 id="top-movies-title" className="text-2xl font-bold">
            Топ-{TOP_MOVIES_COUNT}
          </h2>
          {data && (
            <div className="hidden gap-2 md:flex">
              <ArrowButton
                direction="prev"
                label="Прокрутить назад"
                onClick={() => scrollByPage(-1)}
              />
              <ArrowButton
                direction="next"
                label="Прокрутить вперёд"
                onClick={() => scrollByPage(1)}
              />
            </div>
          )}
        </div>

        {isPending && (
          <ul className={LIST_CLASS} aria-busy="true">
            {Array.from({ length: TOP_MOVIES_COUNT }, (_, index) => (
              <li key={index} className={ITEM_CLASS}>
                <div
                  className={`aspect-2/3 animate-pulse bg-neutral-800 ${CARD_RADIUS_CLASS}`}
                />
              </li>
            ))}
          </ul>
        )}

        {isError && (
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
        )}

        {data && (
          <ul ref={listRef} className={LIST_CLASS}>
            {data.map((card, index) => (
              <li key={card.movieId} className={ITEM_CLASS}>
                <MovieCard movie={card} rank={index + 1} />
              </li>
            ))}
          </ul>
        )}
      </Container>
    </section>
  );
}

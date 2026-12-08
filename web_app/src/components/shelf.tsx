import { useRef, useState } from "react";
import type { ReactNode } from "react";
import { Link } from "react-router";

import { useCurrentOrigin } from "../hooks/use-origin";
import type { OriginState } from "../lib/navigation";
import { Container } from "./container";
import { SliderArrow } from "./slider-arrow";

const LIST_CLASS =
  "flex snap-x snap-mandatory gap-3 overflow-x-auto sm:gap-4 pb-4 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden";

export const SHELF_ITEM_CLASS = "w-28 shrink-0 snap-start sm:w-40 lg:w-44";

export const EPISODE_ITEM_CLASS = "w-64 shrink-0 snap-start sm:w-72";

export const POSTER_ARROW_TOP =
  "top-[5.25rem] sm:top-[7.5rem] lg:top-[8.25rem]";

export const EPISODE_ARROW_TOP = "top-[4.5rem] sm:top-[5.0625rem]";

const ARROW_POSITION =
  "absolute -translate-y-1/2 opacity-0 group-hover/shelf:opacity-100 group-has-[:focus-visible]/shelf:opacity-100 focus-visible:opacity-100";

function ChevronRight() {
  return (
    <svg
      viewBox="0 0 12 20"
      fill="none"
      stroke="currentColor"
      strokeWidth={2.25}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className="h-5 w-3 text-neutral-500"
    >
      <path d="M2.5 2.5L9.5 10l-7 7.5" />
    </svg>
  );
}

interface ShelfProps {
  id: string;
  title: string;
  href?: string;
  children?: ReactNode;
  fallback?: ReactNode;
  busy?: boolean;
  linkState?: OriginState | null;
  className?: string;
  arrowTop?: string;
}

export function Shelf({
  id,
  title,
  href,
  children,
  fallback,
  busy = false,
  linkState,
  className = "py-8",
  arrowTop = POSTER_ARROW_TOP,
}: ShelfProps) {
  const origin = useCurrentOrigin();
  const listRef = useRef<HTMLUListElement>(null);
  const [atStart, setAtStart] = useState(true);
  const [atEnd, setAtEnd] = useState(false);

  const updateEdges = () => {
    const list = listRef.current;
    if (!list) {
      return;
    }
    setAtStart(list.scrollLeft <= 1);
    setAtEnd(list.scrollLeft + list.clientWidth >= list.scrollWidth - 1);
  };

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
    <section aria-labelledby={id} className={className}>
      <Container>
        <h2 id={id} className="mb-4 text-2xl font-bold">
          {href ? (
            <Link
              to={href}
              state={
                linkState === undefined ? origin : (linkState ?? undefined)
              }
              className="group/title inline-flex items-center gap-2"
            >
              {title}
              <ChevronRight />
            </Link>
          ) : (
            title
          )}
        </h2>

        {fallback ?? (
          <div
            className="group/shelf relative"
            onMouseEnter={updateEdges}
            onFocus={updateEdges}
          >
            <ul
              ref={listRef}
              aria-busy={busy || undefined}
              onScroll={updateEdges}
              className={LIST_CLASS}
            >
              {children}
            </ul>

            {!atStart && (
              <SliderArrow
                direction="prev"
                label="Прокрутить назад"
                onClick={() => scrollByPage(-1)}
                className={`${ARROW_POSITION} ${arrowTop} left-2`}
              />
            )}
            {!atEnd && (
              <SliderArrow
                direction="next"
                label="Прокрутить вперёд"
                onClick={() => scrollByPage(1)}
                className={`${ARROW_POSITION} ${arrowTop} right-2`}
              />
            )}
          </div>
        )}
      </Container>
    </section>
  );
}

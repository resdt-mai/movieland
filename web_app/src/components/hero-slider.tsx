import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router";

import { BACKDROP_SIZES, HERO_AUTOPLAY_MS } from "../config";
import { useHeroSlides } from "../hooks/use-hero-slides";
import { useSwipe } from "../hooks/use-swipe";
import { getBackdropUrl } from "../lib/poster";
import type { HeroSlide } from "../types/movie";
import { Container } from "./container";

const HERO_HEIGHT = "h-[min(80svh,52rem)] min-h-[26rem]";

function mod(value: number, divisor: number): number {
  return ((value % divisor) + divisor) % divisor;
}

interface HeroSlideViewProps {
  slide: HeroSlide;
  offset: number;
  dragOffset: number;
  dragging: boolean;
}

function HeroSlideView({
  slide,
  offset,
  dragOffset,
  dragging,
}: HeroSlideViewProps) {
  const backdropUrl = getBackdropUrl(slide.backdropPath, BACKDROP_SIZES.hero);
  const active = offset === 0;
  const animationDuration =
    !dragging && Math.abs(offset) <= 1 ? "duration-500" : "duration-0";
  const meta = [
    slide.year,
    ...slide.genres.slice(0, 3).map((genre) => genre.name),
  ]
    .filter((item) => item !== null)
    .join(" · ");

  return (
    <article
      aria-roledescription="slide"
      aria-hidden={!active}
      inert={!active}
      style={{
        transform: `translateX(calc(${offset * 100}% + ${dragOffset}px))`,
      }}
      className={`absolute inset-0 transition-transform ease-[cubic-bezier(0.32,0.72,0,1)] motion-reduce:transition-none ${animationDuration}`}
    >
      {backdropUrl && (
        <img
          src={backdropUrl}
          alt=""
          draggable={false}
          decoding="async"
          fetchPriority={active ? "high" : "low"}
          className="absolute inset-0 size-full object-cover"
        />
      )}
      <div className="absolute inset-0 bg-linear-to-t from-neutral-950 via-neutral-950/25 to-transparent" />
      <div className="absolute inset-0 bg-linear-to-r from-neutral-950/70 via-transparent to-transparent" />

      <Container className="absolute inset-x-0 bottom-0 pb-14 sm:pb-16">
        <div className="max-w-xl">
          {meta && (
            <p className="text-sm font-medium text-neutral-300">{meta}</p>
          )}
          <h2 className="mt-2 line-clamp-2 text-4xl font-bold tracking-tight sm:text-6xl">
            {slide.title}
          </h2>
          <p className="mt-3 line-clamp-2 text-base text-neutral-300">
            {slide.overview}
          </p>
          <Link
            to={`/movie/${encodeURIComponent(slide.movieId)}`}
            draggable={false}
            className="mt-6 inline-block rounded-lg bg-white px-8 py-3 font-semibold text-black transition-colors hover:bg-neutral-200"
          >
            Смотреть
          </Link>
        </div>
      </Container>
    </article>
  );
}

export function HeroSlider() {
  const { data, isPending } = useHeroSlides();
  const [index, setIndex] = useState(0);
  const [paused, setPaused] = useState(false);

  const slides = data ?? [];
  const count = slides.length;
  const activeIndex = count > 0 ? index % count : 0;
  const half = Math.floor(count / 2);

  const go = useCallback(
    (direction: 1 | -1) => {
      setIndex((current) => mod(current + direction, count));
    },
    [count],
  );

  const { ref, dragOffset, dragging, handlers } = useSwipe<HTMLDivElement>({
    enabled: count > 1,
    onSwipe: go,
  });

  const autoplayPaused = paused || dragging;

  useEffect(() => {
    if (count < 2 || autoplayPaused) {
      return;
    }
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      return;
    }

    const timer = window.setInterval(() => go(1), HERO_AUTOPLAY_MS);
    return () => window.clearInterval(timer);
  }, [count, autoplayPaused, activeIndex, go]);

  if (isPending) {
    return (
      <div
        aria-busy="true"
        className={`${HERO_HEIGHT} animate-pulse bg-neutral-900`}
      />
    );
  }

  if (count === 0) {
    return null;
  }

  return (
    <section
      aria-roledescription="carousel"
      aria-label="Рекомендуем"
      className="relative overflow-hidden"
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
      onFocus={() => setPaused(true)}
      onBlur={() => setPaused(false)}
      onKeyDown={(event) => {
        if (event.key === "ArrowLeft") {
          go(-1);
        } else if (event.key === "ArrowRight") {
          go(1);
        }
      }}
    >
      <div
        ref={ref}
        {...handlers}
        aria-live={paused ? "polite" : "off"}
        className={`relative ${HERO_HEIGHT} touch-pan-y select-none ${
          count > 1 ? "cursor-grab active:cursor-grabbing" : ""
        }`}
      >
        {slides.map((slide, i) => (
          <HeroSlideView
            key={slide.movieId}
            slide={slide}
            offset={mod(i - activeIndex + half, count) - half}
            dragOffset={dragOffset}
            dragging={dragging}
          />
        ))}
      </div>

      {count > 1 && (
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-x-0 bottom-4 flex justify-center gap-2"
        >
          {slides.map((slide, i) => (
            <span
              key={slide.movieId}
              className={`h-1.5 rounded-full transition-all duration-300 ${
                i === activeIndex ? "w-6 bg-white" : "w-1.5 bg-white/40"
              }`}
            />
          ))}
        </div>
      )}
    </section>
  );
}

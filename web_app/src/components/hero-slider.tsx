import { useEffect, useState } from "react";
import { Link } from "react-router";

import { HERO_AUTOPLAY_MS, POSTER_SIZES } from "../config";
import { useHeroSlides } from "../hooks/use-hero-slides";
import { getPosterUrl } from "../lib/poster";
import type { HeroSlide as HeroSlideData } from "../types/movie";
import { ArrowButton } from "./arrow-button";
import { Container } from "./container";

const HERO_MIN_HEIGHT = "min-h-[32rem] md:min-h-[36rem]";

interface HeroSlideViewProps {
  slide: HeroSlideData;
  active: boolean;
}

function HeroSlideView({ slide, active }: HeroSlideViewProps) {
  const backdropUrl = getPosterUrl(slide.posterPath, POSTER_SIZES.card);
  const posterUrl = getPosterUrl(slide.posterPath, POSTER_SIZES.detail);

  return (
    <article
      aria-roledescription="slide"
      aria-hidden={!active}
      inert={!active}
      className={`relative isolate col-start-1 row-start-1 flex items-center transition-opacity duration-700 ${
        active ? "opacity-100" : "opacity-0"
      }`}
    >
      {backdropUrl && (
        <img
          src={backdropUrl}
          alt=""
          className="absolute inset-0 -z-20 h-full w-full scale-125 object-cover blur-3xl"
        />
      )}
      <div className="absolute inset-0 -z-10 bg-linear-to-t from-neutral-950 via-neutral-950/50 to-neutral-950/70" />

      <Container
        className={`flex ${HERO_MIN_HEIGHT} flex-col items-center justify-center gap-8 py-12 md:flex-row md:justify-between md:py-16`}
      >
        <div className="order-2 max-w-xl text-center md:order-1 md:text-left">
          <h2 className="text-3xl font-bold tracking-tight sm:text-5xl">
            {slide.title}
          </h2>
          {slide.overview && (
            <p className="mt-4 line-clamp-4 text-base text-neutral-300">
              {slide.overview}
            </p>
          )}
          <Link
            to={`/movie/${encodeURIComponent(slide.movie_id)}`}
            className="mt-8 inline-block rounded-lg bg-white px-8 py-3 font-semibold text-black transition-colors hover:bg-neutral-200"
          >
            Смотреть
          </Link>
        </div>

        {posterUrl && (
          <img
            src={posterUrl}
            alt=""
            className="order-1 w-40 rounded-xl shadow-2xl sm:w-56 md:order-2 lg:w-72"
          />
        )}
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

  useEffect(() => {
    if (count < 2 || paused) {
      return;
    }
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      return;
    }

    const timer = window.setInterval(() => {
      setIndex((current) => (current + 1) % count);
    }, HERO_AUTOPLAY_MS);

    return () => window.clearInterval(timer);
  }, [count, paused, activeIndex]);

  if (isPending) {
    return (
      <div
        aria-busy="true"
        className={`${HERO_MIN_HEIGHT} animate-pulse bg-neutral-900`}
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
    >
      <div className="grid" aria-live={paused ? "polite" : "off"}>
        {slides.map((slide, i) => (
          <HeroSlideView
            key={slide.movie_id}
            slide={slide}
            active={i === activeIndex}
          />
        ))}
      </div>

      {count > 1 && (
        <>
          <div className="absolute inset-y-0 left-4 hidden items-center md:flex">
            <ArrowButton
              direction="prev"
              label="Предыдущий слайд"
              onClick={() => setIndex((activeIndex - 1 + count) % count)}
            />
          </div>
          <div className="absolute inset-y-0 right-4 hidden items-center md:flex">
            <ArrowButton
              direction="next"
              label="Следующий слайд"
              onClick={() => setIndex((activeIndex + 1) % count)}
            />
          </div>

          <div className="absolute inset-x-0 bottom-4 flex justify-center gap-2">
            {slides.map((slide, i) => (
              <button
                key={slide.movie_id}
                type="button"
                aria-label={`Слайд ${i + 1} из ${count}`}
                aria-current={i === activeIndex ? "true" : undefined}
                onClick={() => setIndex(i)}
                className={`h-2 rounded-full transition-all ${
                  i === activeIndex
                    ? "w-8 bg-white"
                    : "w-2 bg-white/40 hover:bg-white/70"
                }`}
              />
            ))}
          </div>
        </>
      )}
    </section>
  );
}

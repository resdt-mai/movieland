import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { PointerEvent } from "react";
import { Link } from "react-router";

import { BACKDROP_SIZES, HERO_AUTOPLAY_MS } from "../config";
import { useCurrentOrigin } from "../hooks/use-origin";
import { useHeroSlides } from "../hooks/use-hero-slides";
import { getBackdropUrl } from "../lib/poster";
import { getTitlePath } from "../lib/routes";

import { Container } from "./container";
import { SliderArrow } from "./slider-arrow";

const ARROW_CLASS =
  "absolute top-1/2 -translate-y-1/2 opacity-0 group-hover/hero:opacity-100 group-has-[:focus-visible]/hero:opacity-100 focus-visible:opacity-100";

const HERO_HEIGHT = "h-[min(80svh,52rem)] min-h-[26rem]";

const IMAGE_ANIMATION_MS = 900;
const DRIFT_PERCENT = 20;
const IMAGE_SCALE = 1.4;
const EASING = "cubic-bezier(0.32, 0.72, 0, 1)";
const CONTENT_ANIMATION_MS = 300;
const WHEEL_IDLE_MS = 80;
const WHEEL_THRESHOLD = 55;
const POINTER_THRESHOLD = 55;

type Direction = 1 | -1;
type TransitionPhase = "idle" | "prepare" | "running";

function mod(value: number, divisor: number): number {
  return ((value % divisor) + divisor) % divisor;
}

export function HeroSlider() {
  const { data, isPending } = useHeroSlides();
  const origin = useCurrentOrigin();

  const slides = useMemo(() => data ?? [], [data]);
  const count = slides.length;

  const [index, setIndex] = useState(0);
  const [contentIndex, setContentIndex] = useState(0);
  const [outgoingIndex, setOutgoingIndex] = useState<number | null>(null);
  const [direction, setDirection] = useState<Direction>(1);
  const [phase, setPhase] = useState<TransitionPhase>("idle");
  const [contentVisible, setContentVisible] = useState(true);
  const [paused, setPaused] = useState(false);
  const [reducedMotion] = useState(
    () => window.matchMedia("(prefers-reduced-motion: reduce)").matches,
  );

  const activeIndex = count > 0 ? mod(index, count) : 0;
  const visibleContentIndex = count > 0 ? mod(contentIndex, count) : 0;

  const inputRef = useRef<HTMLDivElement>(null);
  const indexRef = useRef(0);
  const lockedRef = useRef(false);

  const pointerStartRef = useRef<{
    x: number;
    y: number;
  } | null>(null);

  const wheelGestureRef = useRef({
    offset: 0,
    consumed: false,
  });

  const wheelIdleTimerRef = useRef<number | undefined>(undefined);
  const unlockTimerRef = useRef<number | undefined>(undefined);

  const startTransition = useCallback(
    (nextDirection: Direction, targetIndex?: number) => {
      if (count < 2 || lockedRef.current) {
        return;
      }

      const currentIndex = mod(indexRef.current, count);
      const nextIndex =
        targetIndex === undefined
          ? mod(currentIndex + nextDirection, count)
          : mod(targetIndex, count);

      if (nextIndex === currentIndex) {
        return;
      }

      lockedRef.current = true;
      indexRef.current = nextIndex;

      setOutgoingIndex(currentIndex);
      setDirection(nextDirection);
      setContentVisible(false);
      setPhase("prepare");
      setIndex(nextIndex);
    },
    [count],
  );

  useEffect(() => {
    indexRef.current = activeIndex;
  }, [activeIndex]);

  useEffect(() => {
    if (phase !== "prepare") {
      return;
    }

    const nextSlide = slides[activeIndex];

    if (!nextSlide) {
      return;
    }

    const image = new Image();

    let frame = 0;
    let started = false;

    const startAnimation = () => {
      if (started) {
        return;
      }

      started = true;

      frame = window.requestAnimationFrame(() => {
        setPhase("running");
      });
    };

    image.onload = startAnimation;
    image.onerror = startAnimation;

    const imageUrl = getBackdropUrl(
      nextSlide.backdropPath,
      BACKDROP_SIZES.hero,
    );

    if (!imageUrl) {
      startAnimation();
      return;
    }

    image.src = imageUrl;

    if (image.complete) {
      startAnimation();
    }

    return () => {
      window.cancelAnimationFrame(frame);
      image.onload = null;
      image.onerror = null;
    };
  }, [phase, activeIndex, slides]);

  useEffect(() => {
    if (phase !== "running") {
      return;
    }

    const timer = window.setTimeout(() => {
      setOutgoingIndex(null);
      setContentIndex(indexRef.current);
      setContentVisible(true);
      setPhase("idle");

      wheelGestureRef.current = {
        offset: 0,
        consumed: false,
      };

      window.clearTimeout(wheelIdleTimerRef.current);
      window.clearTimeout(unlockTimerRef.current);

      unlockTimerRef.current = window.setTimeout(() => {
        lockedRef.current = false;
        wheelGestureRef.current = {
          offset: 0,
          consumed: false,
        };
      }, CONTENT_ANIMATION_MS);
    }, IMAGE_ANIMATION_MS);

    return () => {
      window.clearTimeout(timer);
    };
  }, [phase]);

  useEffect(() => {
    const element = inputRef.current;

    if (!element || count < 2) {
      return;
    }

    const resetWheelGesture = () => {
      wheelGestureRef.current = {
        offset: 0,
        consumed: false,
      };
    };

    const handleWheel = (event: WheelEvent) => {
      const deltaX =
        event.shiftKey && event.deltaX === 0 ? event.deltaY : event.deltaX;

      const isHorizontal =
        Math.abs(deltaX) > Math.abs(event.deltaY) ||
        (event.shiftKey && deltaX !== 0);

      if (!isHorizontal) {
        return;
      }

      event.preventDefault();

      window.clearTimeout(wheelIdleTimerRef.current);

      wheelIdleTimerRef.current = window.setTimeout(
        resetWheelGesture,
        WHEEL_IDLE_MS,
      );

      const gesture = wheelGestureRef.current;

      if (lockedRef.current) {
        gesture.consumed = true;
        return;
      }

      if (gesture.consumed) {
        return;
      }

      gesture.offset += deltaX;

      if (Math.abs(gesture.offset) < WHEEL_THRESHOLD) {
        return;
      }

      gesture.consumed = true;

      startTransition(gesture.offset > 0 ? 1 : -1);
    };

    element.addEventListener("wheel", handleWheel, {
      passive: false,
    });

    return () => {
      element.removeEventListener("wheel", handleWheel);
      window.clearTimeout(wheelIdleTimerRef.current);
    };
  }, [count, startTransition]);

  const handlePointerDown = (event: PointerEvent<HTMLDivElement>) => {
    if (
      lockedRef.current ||
      (event.pointerType === "mouse" && event.button !== 0)
    ) {
      pointerStartRef.current = null;
      return;
    }

    pointerStartRef.current = {
      x: event.clientX,
      y: event.clientY,
    };
  };

  const handlePointerUp = (event: PointerEvent<HTMLDivElement>) => {
    const start = pointerStartRef.current;
    pointerStartRef.current = null;

    if (!start || lockedRef.current) {
      return;
    }

    const deltaX = event.clientX - start.x;
    const deltaY = event.clientY - start.y;

    if (
      Math.abs(deltaX) < POINTER_THRESHOLD ||
      Math.abs(deltaX) <= Math.abs(deltaY)
    ) {
      return;
    }

    startTransition(deltaX < 0 ? 1 : -1);
  };

  const goTo = (target: number) => {
    startTransition(target > activeIndex ? 1 : -1, target);
  };

  const handlePointerCancel = () => {
    pointerStartRef.current = null;
  };

  useEffect(() => {
    return () => {
      window.clearTimeout(wheelIdleTimerRef.current);
      window.clearTimeout(unlockTimerRef.current);
    };
  }, []);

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

  const activeSlide = slides[activeIndex];
  const contentSlide = slides[visibleContentIndex];
  const outgoingSlide = outgoingIndex === null ? null : slides[outgoingIndex];

  const activeBackdrop = getBackdropUrl(
    activeSlide.backdropPath,
    BACKDROP_SIZES.hero,
  );

  const outgoingBackdrop = outgoingSlide
    ? getBackdropUrl(outgoingSlide.backdropPath, BACKDROP_SIZES.hero)
    : null;

  const contentMeta = [
    contentSlide.year,
    ...contentSlide.genres.slice(0, 3).map((genre) => genre.name),
  ]
    .filter((item) => item !== null)
    .join(" · ");

  const driftIn = direction === 1 ? DRIFT_PERCENT : -DRIFT_PERCENT;
  const driftOut = -driftIn;

  const imageTransform = (offset: number) =>
    `translateX(${offset}%) scale(${IMAGE_SCALE})`;

  const imageTransition = `transform ${IMAGE_ANIMATION_MS}ms ${EASING}, opacity ${IMAGE_ANIMATION_MS}ms ${EASING}`;

  const animationRunning = phase === "running";

  return (
    <section
      aria-roledescription="carousel"
      aria-label="Рекомендуем"
      className="group/hero relative overflow-hidden"
      onMouseEnter={() => setPaused(true)}
      onMouseLeave={() => setPaused(false)}
      onFocus={() => setPaused(true)}
      onBlur={() => setPaused(false)}
      onKeyDown={(event) => {
        if (event.key === "ArrowLeft") {
          event.preventDefault();
          startTransition(-1);
        } else if (event.key === "ArrowRight") {
          event.preventDefault();
          startTransition(1);
        }
      }}
    >
      <div
        ref={inputRef}
        onPointerDown={handlePointerDown}
        onPointerUp={handlePointerUp}
        onPointerCancel={handlePointerCancel}
        className={`relative ${HERO_HEIGHT} touch-pan-y select-none ${
          count > 1 ? "cursor-grab active:cursor-grabbing" : ""
        }`}
      >
        <div className="absolute inset-0 overflow-hidden bg-neutral-950">
          {outgoingBackdrop && phase !== "idle" && (
            <img
              key={`slide-${outgoingSlide?.titleId}`}
              src={outgoingBackdrop}
              alt=""
              draggable={false}
              style={{
                transform: imageTransform(animationRunning ? driftOut : 0),
                opacity: 1,
                transition: imageTransition,
              }}
              className="absolute inset-0 size-full object-cover motion-reduce:transition-none!"
            />
          )}

          {activeBackdrop && (
            <img
              key={`slide-${activeSlide.titleId}`}
              src={activeBackdrop}
              alt=""
              draggable={false}
              decoding="async"
              fetchPriority="high"
              style={{
                transform: imageTransform(
                  animationRunning || phase === "idle" ? 0 : driftIn,
                ),
                opacity: animationRunning || phase === "idle" ? 1 : 0,
                transition: imageTransition,
              }}
              className="absolute inset-0 size-full object-cover motion-reduce:transition-none!"
            />
          )}

          <div className="absolute inset-0 bg-linear-to-t from-neutral-950 via-neutral-950/25 to-transparent" />
          <div className="absolute inset-0 bg-linear-to-r from-neutral-950/70 via-transparent to-transparent" />
        </div>

        <Container className="absolute inset-x-0 bottom-0 z-10 pb-14 sm:pb-16">
          <div
            aria-hidden={!contentVisible}
            inert={!contentVisible}
            className={`max-w-xl transition-opacity duration-300 ease-out motion-reduce:duration-0 ${
              contentVisible ? "opacity-100" : "pointer-events-none opacity-0"
            }`}
          >
            {contentMeta && (
              <p className="text-sm font-medium text-neutral-300">
                {contentMeta}
              </p>
            )}

            <h2 className="mt-2 line-clamp-2 text-4xl font-bold tracking-tight sm:text-6xl">
              {contentSlide.title}
            </h2>

            <p className="mt-3 line-clamp-2 text-base text-neutral-300">
              {contentSlide.overview}
            </p>

            <Link
              to={getTitlePath(contentSlide.titleType, contentSlide.titleId)}
              state={origin}
              draggable={false}
              tabIndex={contentVisible ? 0 : -1}
              className="mt-6 inline-block rounded-full bg-white px-8 py-3 font-semibold text-black transition-colors hover:bg-neutral-200"
            >
              Смотреть
            </Link>
          </div>
        </Container>
      </div>

      {count > 1 && (
        <>
          <SliderArrow
            direction="prev"
            label="Предыдущий слайд"
            onClick={() => startTransition(-1)}
            variant="hero"
            className={`${ARROW_CLASS} left-4 sm:left-6`}
          />
          <SliderArrow
            direction="next"
            label="Следующий слайд"
            onClick={() => startTransition(1)}
            variant="hero"
            className={`${ARROW_CLASS} right-4 sm:right-6`}
          />

          <div
            role="group"
            aria-label="Выбор слайда"
            className="absolute inset-x-0 bottom-2 z-20 flex justify-center"
          >
            {slides.map((slide, i) => {
              const isActive = i === activeIndex;

              return (
                <button
                  key={slide.titleId}
                  type="button"
                  aria-label={`Слайд ${i + 1}: ${slide.title}`}
                  aria-current={isActive ? "true" : undefined}
                  onClick={() => goTo(i)}
                  className="group/dot flex h-6 cursor-pointer items-center px-1 focus-visible:outline-none"
                >
                  <span
                    className={`relative block h-1.5 overflow-hidden rounded-full transition-[width,background-color] duration-300 group-focus-visible/dot:ring-2 group-focus-visible/dot:ring-white ${
                      isActive
                        ? `w-8 ${reducedMotion ? "bg-white" : "bg-white/30"}`
                        : "w-1.5 bg-white/40 group-hover/dot:bg-white/70"
                    }`}
                  >
                    {isActive && !reducedMotion && phase === "idle" && (
                      <span
                        key={activeIndex}
                        onAnimationEnd={() => startTransition(1)}
                        style={{
                          animation: `hero-progress ${HERO_AUTOPLAY_MS}ms linear forwards`,
                          animationPlayState: paused ? "paused" : "running",
                        }}
                        className="absolute inset-0 origin-left rounded-full bg-white"
                      />
                    )}
                  </span>
                </button>
              );
            })}
          </div>
        </>
      )}
    </section>
  );
}

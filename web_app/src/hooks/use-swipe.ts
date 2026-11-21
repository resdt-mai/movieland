import type { MouseEvent, PointerEvent } from "react";
import { useEffect, useRef, useState } from "react";

const DRAG_START_PX = 8;
const DISTANCE_RATIO = 0.2;
const MIN_FLICK_PX = 30;
const FLICK_PX_PER_MS = 0.5;
const WHEEL_FLICK_DELTA = 40;
const WHEEL_IDLE_MS = 20;
const WHEEL_VISUAL_IDLE_MS = 180;
const ANIMATION_LOCK_MS = 500;

interface UseSwipeOptions {
  enabled: boolean;
  onSwipe: (direction: 1 | -1) => void;
}

interface DragState {
  pointerId: number;
  x: number;
  y: number;
  time: number;
  dragging: boolean;
}

export function useSwipe<T extends HTMLElement>({
  enabled,
  onSwipe,
}: UseSwipeOptions) {
  const ref = useRef<T>(null);
  const dragRef = useRef<DragState | null>(null);
  const onSwipeRef = useRef(onSwipe);
  useEffect(() => {
    onSwipeRef.current = onSwipe;
  }, [onSwipe]);
  const suppressClickRef = useRef(false);
  const lockUntilRef = useRef(0);
  const [dragOffset, setDragOffset] = useState(0);
  const [dragging, setDragging] = useState(false);

  const onPointerDown = (event: PointerEvent<T>) => {
    if (!enabled || performance.now() < lockUntilRef.current) {
      return;
    }
    if (event.pointerType === "mouse" && event.button !== 0) {
      return;
    }
    dragRef.current = {
      pointerId: event.pointerId,
      x: event.clientX,
      y: event.clientY,
      time: performance.now(),
      dragging: false,
    };
  };

  const onPointerMove = (event: PointerEvent<T>) => {
    const drag = dragRef.current;
    if (!drag || drag.pointerId !== event.pointerId) {
      return;
    }

    const dx = event.clientX - drag.x;
    const dy = event.clientY - drag.y;

    if (!drag.dragging) {
      if (Math.abs(dx) < DRAG_START_PX && Math.abs(dy) < DRAG_START_PX) {
        return;
      }
      if (Math.abs(dy) > Math.abs(dx)) {
        dragRef.current = null;
        return;
      }
      drag.dragging = true;
      event.currentTarget.setPointerCapture(event.pointerId);
      setDragging(true);
    }

    setDragOffset(dx);
  };

  const finish = (event: PointerEvent<T>, cancelled: boolean) => {
    const drag = dragRef.current;
    if (!drag || drag.pointerId !== event.pointerId) {
      return;
    }
    dragRef.current = null;
    if (!drag.dragging) {
      return;
    }

    const dx = event.clientX - drag.x;
    const elapsed = Math.max(performance.now() - drag.time, 1);
    const far =
      Math.abs(dx) >= event.currentTarget.clientWidth * DISTANCE_RATIO;
    const flick =
      Math.abs(dx) >= MIN_FLICK_PX && Math.abs(dx) / elapsed >= FLICK_PX_PER_MS;

    setDragging(false);
    setDragOffset(0);

    suppressClickRef.current = true;
    window.setTimeout(() => {
      suppressClickRef.current = false;
    }, 0);

    if (!cancelled && (far || flick)) {
      lockUntilRef.current = performance.now() + ANIMATION_LOCK_MS;
      onSwipe(dx < 0 ? 1 : -1);
    }
  };

  const onClickCapture = (event: MouseEvent<T>) => {
    if (suppressClickRef.current) {
      event.preventDefault();
      event.stopPropagation();
    }
  };

  useEffect(() => {
    const element = ref.current;

    if (!element || !enabled) {
      return;
    }

    let wheelGestureActive = false;
    let wheelCommitted = false;
    let offset = 0;
    let idleTimer: number | undefined;
    let visualIdleTimer: number | undefined;

    const reset = () => {
      wheelGestureActive = false;
      wheelCommitted = false;
    };

    const handleWheel = (event: WheelEvent) => {
      const deltaX =
        event.shiftKey && event.deltaX === 0 ? event.deltaY : event.deltaX;

      const horizontal =
        Math.abs(deltaX) > Math.abs(event.deltaY) ||
        (event.shiftKey && deltaX !== 0);

      if (!horizontal) {
        return;
      }
      event.preventDefault();

      window.clearTimeout(idleTimer);
      idleTimer = window.setTimeout(reset, WHEEL_IDLE_MS);

      window.clearTimeout(visualIdleTimer);
      visualIdleTimer = window.setTimeout(() => {
        offset = 0;
        setDragging(false);
        setDragOffset(0);
      }, WHEEL_VISUAL_IDLE_MS);

      if (!wheelGestureActive) {
        wheelGestureActive = true;
        wheelCommitted = false;

        if (performance.now() < lockUntilRef.current) {
          wheelCommitted = true;
        }
      }

      if (wheelCommitted) {
        return;
      }

      offset -= deltaX;

      const width = element.clientWidth;

      const far = Math.abs(offset) >= width * DISTANCE_RATIO;
      const flick = Math.abs(deltaX) >= WHEEL_FLICK_DELTA;

      if (!far && !flick) {
        setDragging(true);
        setDragOffset(Math.max(-width, Math.min(width, offset)));
        return;
      }

      const forward = flick ? deltaX > 0 : offset < 0;

      wheelCommitted = true;
      offset = 0;

      setDragging(false);
      setDragOffset(0);

      lockUntilRef.current = performance.now() + ANIMATION_LOCK_MS;

      onSwipeRef.current(forward ? 1 : -1);
    };

    element.addEventListener("wheel", handleWheel, {
      passive: false,
    });

    return () => {
      element.removeEventListener("wheel", handleWheel);
      window.clearTimeout(idleTimer);
      window.clearTimeout(visualIdleTimer);
    };
  }, [enabled]);

  return {
    ref,
    dragOffset,
    dragging,
    handlers: {
      onPointerDown,
      onPointerMove,
      onPointerUp: (event: PointerEvent<T>) => finish(event, false),
      onPointerCancel: (event: PointerEvent<T>) => finish(event, true),
      onClickCapture,
    },
  };
}

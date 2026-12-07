interface SliderArrowProps {
  direction: "prev" | "next";
  label: string;
  onClick: () => void;
}

export function SliderArrow({ direction, label, onClick }: SliderArrowProps) {
  const isPrev = direction === "prev";

  return (
    <button
      type="button"
      aria-label={label}
      onClick={onClick}
      className={`absolute top-1/2 z-20 flex h-28 w-14 -translate-y-1/2 items-center justify-center text-white/70 opacity-0 transition-[opacity,color] duration-300 group-focus-within/hero:opacity-100 group-hover/hero:opacity-100 hover:text-white focus-visible:text-white focus-visible:opacity-100 [@media(hover:none)]:hidden ${
        isPrev ? "left-0" : "right-0"
      }`}
    >
      <svg
        viewBox="0 0 24 48"
        fill="none"
        stroke="currentColor"
        strokeWidth={1.5}
        strokeLinecap="round"
        strokeLinejoin="round"
        aria-hidden="true"
        className="h-12 w-6 drop-shadow-[0_1px_8px_rgba(0,0,0,0.55)]"
      >
        <path d={isPrev ? "M17 6L7 24l10 18" : "M7 6l10 18L7 42"} />
      </svg>
    </button>
  );
}

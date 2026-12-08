interface SliderArrowProps {
  direction: "prev" | "next";
  label: string;
  onClick: () => void;
  variant?: "shelf" | "hero";
  className?: string;
}

const VARIANTS = {
  shelf: {
    button: "h-13 w-7 bg-neutral-900/40 backdrop-blur-md",
    icon: "",
  },
  hero: {
    button: "h-13 w-7 hover:bg-neutral-900/40",
    icon: "drop-shadow-[0_1px_6px_rgba(0,0,0,0.5)]",
  },
} as const;

export function SliderArrow({
  direction,
  label,
  onClick,
  variant = "shelf",
  className = "",
}: SliderArrowProps) {
  const { button, icon } = VARIANTS[variant];

  return (
    <button
      type="button"
      aria-label={label}
      onClick={onClick}
      className={`z-20 flex items-center justify-center rounded-full text-white transition-opacity duration-300 focus-visible:ring-2 focus-visible:ring-white/60 focus-visible:outline-none [@media(hover:none)]:hidden ${button} ${className}`}
    >
      <svg
        viewBox="0 0 14 28"
        fill="none"
        stroke="currentColor"
        strokeWidth={2.25}
        strokeLinecap="round"
        strokeLinejoin="round"
        aria-hidden="true"
        className={`h-7 w-3.5 ${icon} text-neutral-300/70`}
      >
        <path d={direction === "prev" ? "M9 4L5 14l4 10" : "M5 4l4 10-4 10"} />
      </svg>
    </button>
  );
}

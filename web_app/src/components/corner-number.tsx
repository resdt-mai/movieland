interface CornerNumberProps {
  value: number;
  size: "poster" | "still";
}

const SIZES = {
  poster: {
    shade:
      "bg-[radial-gradient(circle_5rem_at_0_0,rgba(0,0,0,0.6),transparent)] sm:bg-[radial-gradient(circle_7rem_at_0_0,rgba(0,0,0,0.6),transparent)]",
    digit: "top-0.5 left-2 text-3xl sm:top-1 sm:left-3 sm:text-4xl",
  },
  still: {
    shade:
      "bg-[radial-gradient(circle_5rem_at_0_0,rgba(0,0,0,0.6),transparent)]",
    digit: "top-1 left-2.5 text-2xl",
  },
} as const;

export function CornerNumber({ value, size }: CornerNumberProps) {
  const { shade, digit } = SIZES[size];

  return (
    <>
      <div
        aria-hidden="true"
        className={`pointer-events-none absolute inset-0 ${shade}`}
      />
      <span
        aria-hidden="true"
        className={`pointer-events-none absolute bg-linear-to-b from-white via-white to-white/60 bg-clip-text leading-none font-black text-transparent ${digit}`}
      >
        {value}
      </span>
    </>
  );
}

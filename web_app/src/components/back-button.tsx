import { Link } from "react-router";

import type { OriginState } from "../lib/navigation";

interface BackButtonProps {
  to: string;
  state?: OriginState;
  label?: string;
}

export function BackButton({ to, state, label = "Назад" }: BackButtonProps) {
  return (
    <Link
      to={to}
      state={state}
      className="inline-flex max-w-full items-center gap-2 rounded-md py-1 pr-2 text-base font-medium text-neutral-400 transition-colors hover:text-neutral-200 focus-visible:text-neutral-200 focus-visible:ring-2 focus-visible:ring-white/50 focus-visible:outline-none"
    >
      <svg
        viewBox="0 0 12 20"
        fill="none"
        stroke="currentColor"
        strokeWidth={2.25}
        strokeLinecap="round"
        strokeLinejoin="round"
        aria-hidden="true"
        className="h-5 w-3 shrink-0"
      >
        <path d="M9.5 2.5L2.5 10l7 7.5" />
      </svg>
      <span className="truncate">{label}</span>
    </Link>
  );
}

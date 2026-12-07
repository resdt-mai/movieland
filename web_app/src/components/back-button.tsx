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
      className="inline-flex h-10 max-w-full items-center gap-1 rounded-full bg-neutral-900/70 pr-4 pl-2.5 text-sm font-medium text-white ring-1 ring-white/15 backdrop-blur-sm transition-colors hover:bg-neutral-800/80"
    >
      <svg
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth={2}
        strokeLinecap="round"
        strokeLinejoin="round"
        aria-hidden="true"
        className="size-5 shrink-0"
      >
        <path d="M15 19l-7-7 7-7" />
      </svg>
      <span className="truncate">{label}</span>
    </Link>
  );
}

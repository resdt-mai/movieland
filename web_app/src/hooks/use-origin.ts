import { useLocation } from "react-router";

import { readOrigin } from "../lib/navigation";
import type { OriginState } from "../lib/navigation";

export function useCurrentOrigin(): OriginState {
  const { pathname, search } = useLocation();
  return { from: `${pathname}${search}` };
}

export function useIncomingOrigin(): string | undefined {
  return readOrigin(useLocation().state);
}

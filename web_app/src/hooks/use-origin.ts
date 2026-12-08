import { useQueryClient } from "@tanstack/react-query";
import { useLocation } from "react-router";

import { getPageLabel, readOrigin } from "../lib/navigation";
import type { Origin, OriginState } from "../lib/navigation";

export function useCurrentOrigin(): OriginState {
  const { pathname, search } = useLocation();
  const queryClient = useQueryClient();

  return {
    from: `${pathname}${search}`,
    fromLabel: getPageLabel(pathname, queryClient),
  };
}

export function useIncomingOrigin(): Origin | undefined {
  return readOrigin(useLocation().state);
}

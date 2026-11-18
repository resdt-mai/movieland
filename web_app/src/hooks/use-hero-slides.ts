import { useQuery } from "@tanstack/react-query";

import { getHeroSlides } from "../api/hero";

export function useHeroSlides() {
  return useQuery({
    queryKey: ["hero-slides"],
    queryFn: ({ signal }) => getHeroSlides(signal),
  });
}

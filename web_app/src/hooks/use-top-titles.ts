import { useQuery } from "@tanstack/react-query";

import { getTopTitles } from "../api/top";

export function useTopTitles() {
  return useQuery({
    queryKey: ["top-titles"],
    queryFn: ({ signal }) => getTopTitles(signal),
  });
}

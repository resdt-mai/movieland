const SIBLINGS = 2;
const MAX_SLOTS = SIBLINGS * 2 + 5;

export type PageItem = number | "ellipsis-start" | "ellipsis-end";

function range(from: number, to: number): number[] {
  return Array.from({ length: to - from + 1 }, (_, i) => from + i);
}

export function getPageItems(page: number, totalPages: number): PageItem[] {
  if (totalPages <= MAX_SLOTS) {
    return range(1, totalPages);
  }

  const left = Math.max(page - SIBLINGS, 1);
  const right = Math.min(page + SIBLINGS, totalPages);
  const showStartEllipsis = left > 3;
  const showEndEllipsis = right < totalPages - 2;
  const edgeCount = 3 + 2 * SIBLINGS;

  if (!showStartEllipsis) {
    return [...range(1, edgeCount), "ellipsis-end", totalPages];
  }

  if (!showEndEllipsis) {
    return [
      1,
      "ellipsis-start",
      ...range(totalPages - edgeCount + 1, totalPages),
    ];
  }

  return [
    1,
    "ellipsis-start",
    ...range(left, right),
    "ellipsis-end",
    totalPages,
  ];
}

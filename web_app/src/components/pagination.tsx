import { Link } from "react-router";

import { getPageItems } from "../lib/pagination";

interface PaginationProps {
  page: number;
  totalPages: number;
  createHref: (page: number) => string;
}

const BASE =
  "inline-flex h-10 min-w-10 items-center justify-center rounded-md px-3 text-sm transition-colors";
const LINK = `${BASE} bg-neutral-800 hover:bg-neutral-700`;
const CURRENT = `${BASE} bg-white font-semibold text-black`;
const DISABLED = `${BASE} bg-neutral-900 text-neutral-600`;

export function Pagination({ page, totalPages, createHref }: PaginationProps) {
  if (totalPages <= 1) {
    return null;
  }

  const items = getPageItems(page, totalPages);

  return (
    <nav
      aria-label="Постраничная навигация"
      className="flex items-center justify-center gap-1.5"
    >
      {page > 1 ? (
        <Link
          to={createHref(page - 1)}
          aria-label="Предыдущая страница"
          className={LINK}
        >
          ‹
        </Link>
      ) : (
        <span aria-hidden="true" className={DISABLED}>
          ‹
        </span>
      )}

      <ul className="hidden items-center gap-1.5 sm:flex">
        {items.map((item) =>
          typeof item === "number" ? (
            <li key={item}>
              {item === page ? (
                <span aria-current="page" className={CURRENT}>
                  {item}
                </span>
              ) : (
                <Link
                  to={createHref(item)}
                  aria-label={`Страница ${item}`}
                  className={LINK}
                >
                  {item}
                </Link>
              )}
            </li>
          ) : (
            <li key={item} aria-hidden="true" className="px-1 text-neutral-500">
              …
            </li>
          ),
        )}
      </ul>

      <span className="px-3 text-sm text-neutral-400 sm:hidden">
        {page} из {totalPages}
      </span>

      {page < totalPages ? (
        <Link
          to={createHref(page + 1)}
          aria-label="Следующая страница"
          className={LINK}
        >
          ›
        </Link>
      ) : (
        <span aria-hidden="true" className={DISABLED}>
          ›
        </span>
      )}
    </nav>
  );
}

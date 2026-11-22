import type { FormEvent } from "react";
import { useCallback, useEffect, useRef, useState } from "react";
import { useSearchParams } from "react-router";

import { SEARCH_DEBOUNCE_MS, SEARCH_MIN_LENGTH } from "../config";

import { Container } from "../components/container";
import { GenreGrid } from "../components/genre-grid";
import { SearchResults } from "../components/search-results";
import { SearchIcon } from "../components/search-icon";

export function SearchPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const urlQuery = searchParams.get("q") ?? "";
  const [input, setInput] = useState(urlQuery);
  const timerRef = useRef<number | undefined>(undefined);
  const inputRef = useRef<HTMLInputElement>(null);

  const cancelPending = useCallback(() => {
    window.clearTimeout(timerRef.current);
  }, []);

  useEffect(() => cancelPending, [cancelPending]);

  const applyQuery = (value: string) => {
    const trimmed = value.trim();
    setSearchParams(trimmed ? { q: trimmed } : {}, { replace: true });
  };

  const handleChange = (value: string) => {
    setInput(value);
    cancelPending();
    timerRef.current = window.setTimeout(
      () => applyQuery(value),
      SEARCH_DEBOUNCE_MS,
    );
  };

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    cancelPending();
    applyQuery(input);
    inputRef.current?.blur();
  };

  const handleClear = () => {
    cancelPending();
    setInput("");
    applyQuery("");
    inputRef.current?.focus();
  };

  const trimmedInput = input.trim();

  let content;
  if (trimmedInput === "") {
    content = <GenreGrid />;
  } else if (trimmedInput.length < SEARCH_MIN_LENGTH) {
    content = (
      <p className="text-center text-neutral-500">
        Введите не меньше {SEARCH_MIN_LENGTH} символов
      </p>
    );
  } else {
    content = <SearchResults query={urlQuery.trim()} />;
  }

  return (
    <Container className="pt-8 pb-12 sm:pt-12">
      <h1 className="sr-only">Поиск фильмов</h1>

      <form role="search" onSubmit={handleSubmit} className="mx-auto max-w-3xl">
        <div className="relative">
          <span className="pointer-events-none absolute inset-y-0 left-6 z-10 flex items-center text-neutral-400">
            <SearchIcon className="size-6" />
          </span>
          <input
            ref={inputRef}
            type="text"
            value={input}
            onChange={(event) => handleChange(event.target.value)}
            placeholder="Название фильма"
            aria-label="Поиск фильмов"
            autoComplete="off"
            autoFocus
            enterKeyHint="search"
            className="w-full rounded-full bg-neutral-900/80 py-4 pr-16 pl-16 text-lg text-white shadow-2xl ring-1 shadow-black/40 ring-white/10 backdrop-blur transition outline-none placeholder:text-neutral-500 focus:ring-2 focus:ring-white/50 sm:py-5 sm:text-xl"
          />
          {input !== "" && (
            <button
              type="button"
              aria-label="Очистить поиск"
              onClick={handleClear}
              className="absolute inset-y-0 right-3 my-auto flex size-10 items-center justify-center rounded-full text-xl text-neutral-400 transition-colors hover:bg-white/10 hover:text-white"
            >
              ×
            </button>
          )}
        </div>
      </form>

      <div className="mt-8 sm:mt-10">{content}</div>
    </Container>
  );
}

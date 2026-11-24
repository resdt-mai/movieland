import asyncio
import logging
import time
from asyncio import Semaphore
from collections.abc import Iterable
from datetime import date
from typing import Any, Iterable, Optional

from aiolimiter import AsyncLimiter
from httpx import AsyncClient, Response, TransportError

from shared.domain.value_objects import GenreSourceId, IMDBId
from title.application.dto import FetchResultDto, FetchStatusDto, GenreSourceDto
from title.application.services import ITitleService
from title.domain.value_objects import TitleDetails

from .errors import TMDBError

logger = logging.getLogger(__name__)

_RETRYABLE_STATUSES = frozenset({429, 500, 502, 503, 504})


class HTTPTMDBTitleService(ITitleService):

    def __init__(
        self,
        client: AsyncClient,
        *,
        max_concurrent_requests: int = 10,
        requests_per_second: int = 30,
        max_attempts: int = 3,
        backoff_base: float = 1.0,
    ) -> None:
        self._client = client
        self._semaphore = Semaphore(max_concurrent_requests)
        self._limiter = AsyncLimiter(requests_per_second, 1)
        self._max_attempts = max_attempts
        self._backoff_base = backoff_base

    async def fetch(self, imdb_ids: Iterable[IMDBId]) -> list[FetchResultDto]:
        unique_ids = list(dict.fromkeys(imdb_ids))
        total = len(unique_ids)

        if not total:
            return []

        started = time.monotonic()

        logger.info("TMDB fetch started: %d IMDb IDs", total)

        tasks = [self._fetch_one(imdb_id) for imdb_id in unique_ids]
        results = await asyncio.gather(*tasks)

        successes = sum(r.status == FetchStatusDto.SUCCESS for r in results)
        not_found = sum(r.status == FetchStatusDto.NOT_FOUND for r in results)
        failures = sum(r.status == FetchStatusDto.FAILED for r in results)

        elapsed = time.monotonic() - started

        logger.info(
            "TMDB fetch finished: %d total, %d success, "
            "%d not found, %d failed, %.1fs",
            total,
            successes,
            not_found,
            failures,
            elapsed,
        )

        if failures:
            logger.warning("TMDB: %d of %d requests failed", failures, total)

        return results

    async def _fetch_one(self, imdb_id: IMDBId) -> FetchResultDto:
        for attempt in range(1, self._max_attempts + 1):
            try:
                async with self._semaphore:
                    async with self._limiter:
                        response = await self._client.get(
                            f"/find/{imdb_id.value}",
                            params={"external_source": "imdb_id", "language": "ru-RU"},
                        )

                if response.status_code in _RETRYABLE_STATUSES:
                    if attempt < self._max_attempts:
                        await self._retry(
                            imdb_id,
                            attempt,
                            f"status {response.status_code}",
                            response,
                        )
                        continue

                    return FetchResultDto(
                        imdb_id=imdb_id,
                        status=FetchStatusDto.FAILED,
                        error=f"TMDB returned {response.status_code}",
                    )

                if response.status_code >= 400:
                    if response.status_code in (401, 403):
                        raise TMDBError(
                            f"TMDB authentication failed: " f"{response.status_code}"
                        )

                    return FetchResultDto(
                        imdb_id=imdb_id,
                        status=FetchStatusDto.FAILED,
                        error=f"TMDB returned {response.status_code}",
                    )

                payload = response.json()

                tmdb_id = self._extract_tmdb_id(imdb_id, payload)

                if tmdb_id is None:
                    return FetchResultDto(
                        imdb_id=imdb_id,
                        status=FetchStatusDto.NOT_FOUND,
                    )

                async with self._semaphore:
                    async with self._limiter:
                        details_response = await self._client.get(
                            f"/movie/{tmdb_id}",
                            params={"language": "ru-RU"},
                        )

                details_response.raise_for_status()
                return self._parse_title(imdb_id, details_response.json())

            except TransportError as exc:
                if attempt == self._max_attempts:
                    logger.exception(
                        "TMDB connection failed for %s after %d attempts",
                        imdb_id,
                        attempt,
                    )

                    return FetchResultDto(
                        imdb_id=imdb_id,
                        status=FetchStatusDto.FAILED,
                        error=str(exc),
                    )

                logger.warning(
                    "TMDB connection failed (%s: %s), " "attempt %d/%d: %s",
                    type(exc).__name__,
                    exc,
                    attempt,
                    self._max_attempts,
                    imdb_id,
                )

                await self._retry(imdb_id, attempt, f"{type(exc).__name__}: {exc}")

        raise AssertionError("unreachable")

    async def _retry(
        self,
        imdb_id: IMDBId,
        attempt: int,
        reason: str,
        response: Optional[Response] = None,
    ) -> None:
        delay = self._backoff_base * 2 ** (attempt - 1)

        if response is not None:
            retry_after = response.headers.get("Retry-After")
            if retry_after:
                try:
                    delay = max(delay, float(retry_after))
                except ValueError:
                    pass

        delay = min(delay, 60.0)

        logger.warning(
            "TMDB request failed (%s), attempt %d/%d, " "retry in %.1fs: %s",
            reason,
            attempt,
            self._max_attempts,
            delay,
            imdb_id.value,
        )

        await asyncio.sleep(delay)

    @staticmethod
    def _extract_tmdb_id(imdb_id: IMDBId, payload: dict[str, Any]) -> int | None:
        titles = payload.get("movie_results")

        if not isinstance(titles, list):
            raise TMDBError(
                f"Unexpected TMDB response for {imdb_id.value}: "
                "missing movie_results"
            )

        if not titles:
            return None

        return titles[0]["id"]

    @staticmethod
    def _parse_title(imdb_id: IMDBId, payload: dict[str, Any]) -> FetchResultDto:
        try:
            release_date = payload.get("release_date", "").strip()
            try:
                release_date = date.fromisoformat(release_date)
            except Exception:
                release_date = None

            title_details = TitleDetails(
                name=payload["title"],
                original_name=payload["original_title"],
                overview=payload.get("overview"),
                poster_path=payload.get("poster_path"),
                backdrop_path=payload.get("backdrop_path"),
                is_adult=payload.get("adult", True),
                budget=payload.get("budget") or None,
                revenue=payload.get("revenue") or None,
                popularity=payload.get("popularity"),
                vote_average=payload.get("vote_average"),
                vote_count=payload.get("vote_count"),
                release_date=release_date,
                runtime=payload.get("runtime") or None,
            )

            genres: Optional[list[GenreSourceDto]] = []
            for genre_data in payload.get("genres", []):
                genre = GenreSourceDto(
                    id=GenreSourceId(str(genre_data["id"])),
                    name=genre_data["name"],
                )
                genres.append(genre)
            genres = genres or None

        except (KeyError, TypeError) as exc:
            raise TMDBError(f"Invalid title data returned for {imdb_id.value}") from exc

        return FetchResultDto(
            imdb_id=imdb_id,
            status=FetchStatusDto.SUCCESS,
            title_details=title_details,
            genres=genres,
        )

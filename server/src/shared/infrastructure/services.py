import asyncio
import logging
import time
from asyncio import Semaphore
from datetime import date
from typing import Any, Iterable, Optional

from aiolimiter import AsyncLimiter
from httpx import AsyncClient, Response, TransportError

from series.application.dto import CandidateDto as SeasonCandidateDto
from series.application.dto import FetchResultDto as SeasonFetchResultDto
from series.application.dto import FetchStatusDto as SeasonFetchStatusDto
from series.application.services import ISeasonService
from series.domain.value_objects import Episode, SeasonDetails, SeasonKey
from shared.domain.value_objects import GenreSourceId, IMDBId
from title.application.dto import FetchResultDto as TitleFetchResultDto
from title.application.dto import FetchStatusDto as TitleFetchStatusDto
from title.application.dto import GenreSourceDto
from title.application.services import ITitleService
from title.domain.value_objects import TitleDetails, TitleStatus, TitleType

from .errors import TMDBError

logger = logging.getLogger(__name__)

_RETRYABLE_STATUSES = frozenset({429, 500, 502, 503, 504})

_DETAILS_PATHS = {
    TitleType.MOVIE: "/movie",
    TitleType.TV_SERIES: "/tv",
}
_COMPLETED_SERIES_STATUSES = frozenset({"Ended", "Canceled"})


class _RequestFailedError(Exception):
    pass


class _NotFoundError(_RequestFailedError):
    pass


class HTTPTMDBService(ITitleService, ISeasonService):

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

    async def fetch_titles(
        self,
        imdb_ids: Iterable[IMDBId],
    ) -> list[TitleFetchResultDto]:
        unique_ids = list(dict.fromkeys(imdb_ids))
        total = len(unique_ids)

        if not total:
            return []

        started = time.monotonic()

        logger.info("TMDB fetch started: %d IMDb IDs", total)

        tasks = [self._fetch_one(imdb_id) for imdb_id in unique_ids]
        results = await asyncio.gather(*tasks)

        successes = sum(r.status == TitleFetchStatusDto.SUCCESS for r in results)
        not_found = sum(r.status == TitleFetchStatusDto.NOT_FOUND for r in results)
        failures = sum(r.status == TitleFetchStatusDto.FAILED for r in results)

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

    async def fetch_seasons(
        self,
        candidates: Iterable[SeasonCandidateDto],
    ) -> list[SeasonFetchResultDto]:
        unique = list(dict.fromkeys(candidates))
        if not unique:
            return []

        started = time.monotonic()
        logger.info("TMDB seasons fetch started: %d seasons", len(unique))

        results = list(await asyncio.gather(*(self._fetch_season(c) for c in unique)))

        counts = {s: sum(r.status is s for r in results) for s in SeasonFetchStatusDto}
        logger.info(
            "TMDB seasons fetch finished: %d success, %d not found, %d failed, %.1fs",
            counts[SeasonFetchStatusDto.SUCCESS],
            counts[SeasonFetchStatusDto.NOT_FOUND],
            counts[SeasonFetchStatusDto.FAILED],
            time.monotonic() - started,
        )
        return results

    async def _fetch_season(
        self,
        candidate: SeasonCandidateDto,
    ) -> SeasonFetchResultDto:
        key = candidate.key
        label = f"tv:{candidate.tmdb_id}/season:{key.number}"
        try:
            payload = await self._get_json(
                label,
                f"/tv/{candidate.tmdb_id}/season/{key.number}",
                {"language": "ru-RU"},
            )
        except _NotFoundError:
            return SeasonFetchResultDto(key=key, status=SeasonFetchStatusDto.NOT_FOUND)
        except _RequestFailedError as exc:
            return SeasonFetchResultDto(
                key=key, status=SeasonFetchStatusDto.FAILED, error=str(exc)
            )

        return self._parse_season(key, payload)

    @classmethod
    def _parse_season(
        cls,
        key: SeasonKey,
        payload: dict[str, Any],
    ) -> SeasonFetchResultDto:
        try:
            details = SeasonDetails(
                name=payload.get("name"),
                overview=payload.get("overview"),
                poster_path=payload.get("poster_path"),
                air_date=cls._parse_date(payload.get("air_date")),
            )

            raw_episodes = payload.get("episodes")
            if not isinstance(raw_episodes, list):
                raise ValueError("missing episodes")

            episodes: dict[int, Episode] = {}
            for raw in raw_episodes:
                episode = Episode(
                    number=raw["episode_number"],
                    name=raw.get("name"),
                    overview=raw.get("overview"),
                    still_path=raw.get("still_path"),
                    air_date=cls._parse_date(raw.get("air_date")),
                    runtime=raw.get("runtime") or None,
                )
                episodes[episode.number] = episode
        except (KeyError, TypeError, ValueError) as exc:
            logger.warning("TMDB: invalid season data for %s: %s", key, exc)
            return SeasonFetchResultDto(
                key=key,
                status=SeasonFetchStatusDto.FAILED,
                error=f"Invalid season data: {exc}",
            )

        return SeasonFetchResultDto(
            key=key,
            status=SeasonFetchStatusDto.SUCCESS,
            details=details,
            episodes=list(episodes.values()),
        )

    async def _fetch_one(self, imdb_id: IMDBId) -> TitleFetchResultDto:
        try:
            found = await self._get_json(
                imdb_id.value,
                f"/find/{imdb_id.value}",
                {"external_source": "imdb_id", "language": "ru-RU"},
            )
            target = self._extract_target(imdb_id, found)
            if target is None:
                return TitleFetchResultDto(
                    imdb_id=imdb_id, status=TitleFetchStatusDto.NOT_FOUND
                )

            title_type, tmdb_id = target
            payload = await self._get_json(
                imdb_id.value,
                f"{_DETAILS_PATHS[title_type]}/{tmdb_id}",
                {"language": "ru-RU"},
            )
        except _RequestFailedError as exc:
            return TitleFetchResultDto(
                imdb_id=imdb_id,
                status=TitleFetchStatusDto.FAILED,
                error=str(exc),
            )

        return self._parse_title(imdb_id, title_type, tmdb_id, payload)

    async def _get_json(
        self,
        label: str,
        path: str,
        params: dict[str, str],
    ) -> dict[str, Any]:
        for attempt in range(1, self._max_attempts + 1):
            try:
                async with self._semaphore:
                    async with self._limiter:
                        response = await self._client.get(path, params=params)
            except TransportError as exc:
                if attempt == self._max_attempts:
                    logger.exception(
                        "TMDB connection failed for %s after %d attempts",
                        label,
                        attempt,
                    )
                    raise _RequestFailedError(str(exc)) from exc
                await self._retry(label, attempt, f"{type(exc).__name__}: {exc}")
                continue

            status = response.status_code
            if status in _RETRYABLE_STATUSES:
                if attempt == self._max_attempts:
                    raise _RequestFailedError(f"TMDB returned {status}")
                await self._retry(label, attempt, f"status {status}", response)
                continue

            if status in (401, 403):
                raise TMDBError(f"TMDB authentication failed: {status}")
            if status == 404:
                raise _NotFoundError("TMDB returned 404")
            if status >= 400:
                raise _RequestFailedError(f"TMDB returned {status}")

            try:
                payload = response.json()
            except ValueError as exc:
                raise _RequestFailedError("TMDB returned invalid JSON") from exc
            if not isinstance(payload, dict):
                raise _RequestFailedError("TMDB returned unexpected payload")
            return payload

        raise AssertionError("unreachable")

    async def _retry(
        self,
        label: str,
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
            "TMDB request failed (%s), attempt %d/%d, retry in %.1fs: %s",
            reason,
            attempt,
            self._max_attempts,
            delay,
            label,
        )

        await asyncio.sleep(delay)

    @staticmethod
    def _extract_target(
        imdb_id: IMDBId,
        payload: dict[str, Any],
    ) -> Optional[tuple[TitleType, int]]:
        movies = payload.get("movie_results")
        series = payload.get("tv_results")

        if not isinstance(movies, list) or not isinstance(series, list):
            raise TMDBError(
                f"Unexpected TMDB response for {imdb_id.value}: "
                "missing movie_results or tv_results"
            )

        if movies and series:
            logger.warning(
                "TMDB: %s matches both a movie and a series, skipping",
                imdb_id.value,
            )
            return None

        if movies:
            return TitleType.MOVIE, movies[0]["id"]
        if series:
            return TitleType.TV_SERIES, series[0]["id"]
        return None

    @classmethod
    def _parse_title(
        cls,
        imdb_id: IMDBId,
        title_type: TitleType,
        tmdb_id: int,
        payload: dict[str, Any],
    ) -> TitleFetchResultDto:
        is_movie = title_type is TitleType.MOVIE
        try:
            title_details = TitleDetails(
                title_type=title_type,
                title_status=cls._status(title_type, payload.get("status")),
                name=payload["title" if is_movie else "name"],
                original_name=payload[
                    "original_title" if is_movie else "original_name"
                ],
                overview=payload.get("overview"),
                poster_path=payload.get("poster_path"),
                backdrop_path=payload.get("backdrop_path"),
                is_adult=payload.get("adult", True),
                budget=payload.get("budget") or None,
                revenue=payload.get("revenue") or None,
                popularity=payload.get("popularity"),
                vote_average=payload.get("vote_average"),
                vote_count=payload.get("vote_count"),
                release_date=cls._parse_date(
                    payload.get("release_date" if is_movie else "first_air_date")
                ),
                runtime=cls._runtime(is_movie, payload),
            )

            genres: Optional[list[GenreSourceDto]] = [
                GenreSourceDto(
                    id=GenreSourceId(str(genre_data["id"])),
                    name=genre_data["name"],
                )
                for genre_data in payload.get("genres", [])
            ] or None
        except (KeyError, TypeError, ValueError) as exc:
            logger.warning("TMDB: invalid title data for %s: %s", imdb_id.value, exc)
            return TitleFetchResultDto(
                imdb_id=imdb_id,
                status=TitleFetchStatusDto.FAILED,
                error=f"Invalid title data: {exc}",
            )

        return TitleFetchResultDto(
            imdb_id=imdb_id,
            status=TitleFetchStatusDto.SUCCESS,
            tmdb_id=tmdb_id,
            title_details=title_details,
            genres=genres,
        )

    @staticmethod
    def _status(title_type: TitleType, raw_status: Any) -> TitleStatus:
        if title_type is TitleType.MOVIE or raw_status in _COMPLETED_SERIES_STATUSES:
            return TitleStatus.COMPLETED
        return TitleStatus.RUNNING

    @staticmethod
    def _runtime(is_movie: bool, payload: dict[str, Any]) -> Optional[int]:
        if is_movie:
            return payload.get("runtime") or None

        runtimes = payload.get("episode_run_time")
        if isinstance(runtimes, list) and runtimes:
            return runtimes[0] or None

        last_episode = payload.get("last_episode_to_air")
        if isinstance(last_episode, dict):
            return last_episode.get("runtime") or None
        return None

    @staticmethod
    def _parse_date(value: Any) -> Optional[date]:
        if not isinstance(value, str) or not value.strip():
            return None
        try:
            return date.fromisoformat(value.strip())
        except ValueError:
            return None

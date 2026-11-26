import asyncio
import logging
import time
from typing import Any, Optional

from httpx import URL, AsyncClient, TransportError

from shared.domain.value_objects import ExternalVideoSourceId, IMDBId
from video_source.application.dto import ExternalVideoSourceDto
from video_source.application.errors import ProviderError
from video_source.application.services import IVideoSourceProvider
from video_source.domain.value_objects import VideoSourceData, VideoSourceKey

logger = logging.getLogger(__name__)

_RETRYABLE_STATUSES = frozenset({429, 500, 502, 503, 504})
_PROGRESS_EVERY_PAGES = 100


class HTTPKodikProvider(IVideoSourceProvider):

    def __init__(
        self,
        client: AsyncClient,
        *,
        api_key: Optional[str] = None,
        token_param: str = "token",
        sources_path: str = "/list",
        page_size: int = 100,
        max_attempts: int = 3,
        backoff_base: float = 1.0,
        max_pages: int = 10_000,
    ) -> None:
        self._client = client
        self._api_key = api_key
        self._token_param = token_param
        self._sources_path = sources_path
        self._page_size = page_size
        self._max_attempts = max_attempts
        self._backoff_base = backoff_base
        self._max_pages = max_pages

    async def fetch(self) -> list[ExternalVideoSourceDto]:
        sources: dict[VideoSourceKey, ExternalVideoSourceDto] = {}
        loaded_ids: set[ExternalVideoSourceId] = set()
        skipped = 0
        total: Optional[int] = None
        page_no = 0
        started = time.monotonic()
        invalid_entries = 0
        duplicates = 0

        page_url: Optional[URL] = (
            URL(self._sources_path)
            .copy_set_param("limit", self._page_size)
            .copy_set_param("with_seasons", True)
            .copy_set_param("with_episodes", True)
        )
        seen_urls: set[str] = set()

        logger.info("Provider fetch started (page size %d)", self._page_size)

        while page_url is not None:
            key = str(page_url)
            if key in seen_urls or len(seen_urls) >= self._max_pages:
                raise ProviderError(f"Pagination loop or page limit exceeded at {key}")
            seen_urls.add(key)

            payload = await self._fetch_page(page_url)
            page_no += 1

            if total is None:
                raw_total = payload.get("total")
                total = raw_total if isinstance(raw_total, int) else None
                if total is not None:
                    logger.info("Provider reports total=%d items", total)

            results = self._extract_results(payload)
            for raw in results:
                if not isinstance(raw, dict):
                    skipped += 1
                    continue

                try:
                    if "seasons" in raw:
                        episodes, invalid = self._parse_series(raw)
                        invalid_entries += invalid
                        if not episodes:
                            skipped += 1
                        parsed = episodes
                    else:
                        movie = self._parse_movie(raw)
                        if movie is None:
                            skipped += 1
                        parsed = [movie] if movie else []
                except ValueError:
                    skipped += 1
                    continue

                for source in parsed:
                    if source.key in sources:
                        duplicates += 1
                    sources[source.key] = source
                    loaded_ids.add(source.key.external_id)

            logger.debug("Provider page %d: %d items", page_no, len(results))
            if page_no % _PROGRESS_EVERY_PAGES == 0:
                logger.info(
                    "Provider progress: page %d, collected %d of %s (%.1fs)",
                    page_no,
                    len(loaded_ids),
                    total if total is not None else "?",
                    time.monotonic() - started,
                )

            next_page = payload.get("next_page")
            page_url = (
                self._resolve_next_page(next_page)
                if isinstance(next_page, str) and next_page
                else None
            )

        logger.info(
            "Provider fetch finished: %d pages, %d sources, %d skipped, %.1fs",
            page_no,
            len(sources),
            skipped,
            time.monotonic() - started,
        )
        if skipped:
            logger.warning("Provider: skipped %d items without usable ids", skipped)
        if total is not None and len(sources) + skipped != total:
            logger.warning(
                "Provider: total=%d, received=%d (skipped=%d)",
                total,
                len(loaded_ids),
                skipped,
            )
        if invalid_entries:
            logger.warning("Provider: invalid_entries=%d)", invalid_entries)
        if duplicates:
            logger.warning("Provider: duplicated=%d)", duplicates)

        return list(sources.values())

    def _resolve_next_page(self, next_page: str) -> URL:
        url = URL(next_page)
        if url.is_absolute_url:
            base = self._client.base_url
            if (url.scheme, url.host, url.port) != (base.scheme, base.host, base.port):
                raise ProviderError("next_page points to a foreign host")
        return url.copy_remove_param(self._token_param)

    async def _fetch_page(self, page_url: URL) -> dict[str, Any]:
        request_url = (
            page_url.copy_set_param(self._token_param, self._api_key)
            if self._api_key
            else page_url
        )

        for attempt in range(1, self._max_attempts + 1):
            try:
                response = await self._client.get(request_url)
            except TransportError as exc:
                error: Exception = exc
                reason = type(exc).__name__
            else:
                status = response.status_code
                if status not in _RETRYABLE_STATUSES:
                    if status >= 400:
                        raise ProviderError(
                            f"Provider returned {status} for {page_url}"
                        )
                    try:
                        payload = response.json()
                    except ValueError as exc:
                        raise ProviderError(f"Invalid JSON from {page_url}") from exc
                    if not isinstance(payload, dict):
                        raise ProviderError(f"Unexpected payload type from {page_url}")
                    return payload
                error = ProviderError(f"Provider returned {status}")
                reason = f"status {status}"

            if attempt == self._max_attempts:
                raise ProviderError(
                    f"Failed to fetch {page_url} after {attempt} attempts"
                ) from error

            delay = self._backoff_base * 2 ** (attempt - 1)
            logger.warning(
                "Provider request failed (%s), attempt %d/%d, retry in %.1fs: %s",
                reason,
                attempt,
                self._max_attempts,
                delay,
                page_url,
            )
            await asyncio.sleep(delay)

        raise AssertionError("unreachable")

    @staticmethod
    def _extract_results(payload: dict[str, Any]) -> list[dict[str, Any]]:
        results = payload.get("results")
        if not isinstance(results, list):
            raise ProviderError("Response has no 'results' list")
        return results

    @staticmethod
    def _text(value: Any) -> str:
        return value.strip() if isinstance(value, str) else ""

    @staticmethod
    def _number(value: Any) -> Optional[int]:
        if isinstance(value, str) and value.isascii() and value.isdigit():
            return int(value)
        return None

    @staticmethod
    def _translation_title(raw: dict[str, Any]) -> Optional[str]:
        translation = raw.get("translation")
        if not isinstance(translation, dict):
            return None
        title = translation.get("title")
        return title if isinstance(title, str) else None

    @classmethod
    def _parse_movie(cls, raw: dict[str, Any]) -> Optional[ExternalVideoSourceDto]:
        provider_id = raw.get("id")
        imdb_id = cls._text(raw.get("imdb_id"))
        iframe_url = cls._text(raw.get("link"))

        if not provider_id or not imdb_id or not iframe_url:
            return None

        return ExternalVideoSourceDto(
            key=VideoSourceKey(
                external_id=ExternalVideoSourceId(str(provider_id)),
                season_number=None,
                episode_number=None,
            ),
            data=VideoSourceData(
                imdb_id=IMDBId(imdb_id),
                translation_title=cls._translation_title(raw),
                iframe_url=iframe_url,
            ),
        )

    @classmethod
    def _parse_series(
        cls,
        raw: dict[str, Any],
    ) -> tuple[list[ExternalVideoSourceDto], int]:
        provider_id = raw.get("id")
        imdb_id = cls._text(raw.get("imdb_id"))
        seasons = raw.get("seasons")

        if not provider_id or not imdb_id or not isinstance(seasons, dict):
            return [], 0

        translation_title = cls._translation_title(raw)
        episodes: list[ExternalVideoSourceDto] = []
        invalid = 0

        for raw_season, season in seasons.items():
            season_number = cls._number(raw_season)
            episode_map = season.get("episodes") if isinstance(season, dict) else None
            if season_number is None or not isinstance(episode_map, dict):
                invalid += 1
                continue

            for raw_episode, link in episode_map.items():
                episode_number = cls._number(raw_episode)
                iframe_url = cls._text(link)
                if episode_number is None or not iframe_url:
                    invalid += 1
                    continue

                episodes.append(
                    ExternalVideoSourceDto(
                        key=VideoSourceKey(
                            external_id=ExternalVideoSourceId(str(provider_id)),
                            season_number=season_number,
                            episode_number=episode_number,
                        ),
                        data=VideoSourceData(
                            imdb_id=IMDBId(imdb_id),
                            translation_title=translation_title,
                            iframe_url=iframe_url,
                        ),
                    )
                )

        return episodes, invalid

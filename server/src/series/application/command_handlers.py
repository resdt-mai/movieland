import logging
from datetime import datetime, timedelta, timezone
from itertools import batched
from typing import Callable

from series.domain.entities import Season
from shared.application.unit_of_work import CinemaUnitOfWork

from .commands import FetchSeasonsCommand
from .dto import CandidateDto, FetchStatusDto
from .services import ISeasonService

logger = logging.getLogger(__name__)


class FetchSeasonsHandler:

    def __init__(
        self,
        uow_factory: Callable[[], CinemaUnitOfWork],
        season_service: ISeasonService,
        running_cooldown: timedelta,
        completed_cooldown: timedelta,
        batch_size: int = 100,
    ) -> None:
        self._uow_factory = uow_factory
        self._season_service = season_service
        self._running_cooldown = running_cooldown
        self._completed_cooldown = completed_cooldown
        self._batch_size = batch_size

    async def execute(self, command: FetchSeasonsCommand) -> None:
        now = datetime.now(timezone.utc)

        async with self._uow_factory() as uow:
            candidates = await uow.season_candidates.find(
                now=now,
                running_cooldown=self._running_cooldown,
                completed_cooldown=self._completed_cooldown,
            )

        logger.info("Season candidates: %d", len(candidates))

        for batch in batched(candidates, self._batch_size):
            await self._fetch_batch(list(batch))

    async def _fetch_batch(self, candidates: list[CandidateDto]) -> None:
        results = await self._season_service.fetch_seasons(candidates)
        now = datetime.now(timezone.utc)

        async with self._uow_factory() as uow:
            existing = await uow.season.get_by_keys(r.key for r in results)
            season_map = {season.key: season for season in existing}

            to_save: list[Season] = []
            for result in results:
                if result.status is FetchStatusDto.FAILED:
                    continue

                season = season_map.get(result.key)

                if result.status is FetchStatusDto.NOT_FOUND:
                    if season is None:
                        season = Season.create_not_found(
                            title_id=result.key.title_id,
                            number=result.key.number,
                            fetched_at=now,
                        )
                    else:
                        season.mark_not_found(now)
                else:
                    if result.details is None or result.episodes is None:
                        logger.warning("Incomplete season result: %s", result.key)
                        continue

                    if season is None:
                        season = Season.create_fetched(
                            title_id=result.key.title_id,
                            number=result.key.number,
                            details=result.details,
                            episodes=result.episodes,
                            fetched_at=now,
                        )
                    else:
                        season.refresh(
                            details=result.details,
                            episodes=result.episodes,
                            fetched_at=now,
                        )

                to_save.append(season)

            await uow.season.save_many(to_save)
            await uow.commit()

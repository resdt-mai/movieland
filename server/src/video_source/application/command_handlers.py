from itertools import batched
from typing import Callable

from shared.application.unit_of_work import CinemaUnitOfWork
from video_source.domain.entities import VideoSource

from .commands import UpdateVideoSourcesCommand
from .errors import PartialContentError
from .services import IVideoSourceProvider

_UPDATE_BATCH_SIZE = 5_000


class UpdateVideoSourcesHandler:
    def __init__(
        self,
        uow_factory: Callable[[], CinemaUnitOfWork],
        provider: IVideoSourceProvider,
        degradation_coefficient: float,
    ) -> None:
        self._uow_factory = uow_factory
        self._provider = provider
        self._degradation_coefficient = degradation_coefficient

    async def execute(self, command: UpdateVideoSourcesCommand) -> None:
        fetched_sources = await self._provider.fetch()
        found_keys = {source.key for source in fetched_sources}

        async with self._uow_factory() as uow:
            active_amount = await uow.video_source.count_active_by_provider()

        if len(found_keys) < active_amount * self._degradation_coefficient:
            raise PartialContentError

        for batch in batched(fetched_sources, _UPDATE_BATCH_SIZE):
            async with self._uow_factory() as uow:
                batch_map = {fetched.key: fetched for fetched in batch}
                existing_sources = await uow.video_source.get_by_keys(batch_map.keys())
                source_map = {source.key: source for source in existing_sources}

                updated_sources: list[VideoSource] = []

                for key, fetched in batch_map.items():
                    source = source_map.get(key)

                    if source is None:
                        source = VideoSource.create(key=key, data=fetched.data)
                    else:
                        source.activate()
                        source.update_data(fetched.data)

                    updated_sources.append(source)

                await uow.video_source.save_many(updated_sources)
                await uow.commit()

        async with self._uow_factory() as uow:
            await uow.video_source.deactivate_except(found_keys)
            await uow.commit()

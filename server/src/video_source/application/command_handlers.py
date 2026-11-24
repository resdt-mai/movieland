from typing import Callable

from shared.application.unit_of_work import CinemaUnitOfWork
from video_source.domain.entities import VideoSource
from video_source.domain.value_objects import VideoSourceData

from .commands import UpdateVideoSourcesCommand
from .errors import PartialContentError
from .services import IVideoSourceProvider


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
        found_ids = {fs.external_id for fs in fetched_sources}

        async with self._uow_factory() as uow:
            sources = await uow.video_source.get_by_provider()
            source_map = {s.external_id: s for s in sources}

            active_amount = sum(1 for s in source_map.values() if s.is_active)
            if len(fetched_sources) < active_amount * self._degradation_coefficient:
                raise PartialContentError

            for source in source_map.values():
                if source.external_id not in found_ids:
                    source.mark_not_found()

            for fetched_source in fetched_sources:
                if fetched_source.external_id not in source_map:
                    source = VideoSource.create(
                        external_id=fetched_source.external_id,
                        data=VideoSourceData(
                            title_key=fetched_source.data.title_key,
                            translation_title=fetched_source.data.translation_title,
                            iframe_url=fetched_source.data.iframe_url,
                        ),
                    )
                    source_map[fetched_source.external_id] = source
                else:
                    source = source_map[fetched_source.external_id]
                    source.mark_found()
                    source.update_data(fetched_source.data)

            await uow.video_source.save_many(source_map.values())
            await uow.commit()

from typing import Callable

from movie_source.domain.entities import MovieSource
from movie_source.domain.value_objects import MovieData
from shared.application.unit_of_work import MovieUnitOfWork

from .commands import UpdateSourcesCommand
from .errors import PartialContentError, ProviderError
from .services import IProviderService


class UpdateSourcesHandler:

    def __init__(
        self,
        uow_factory: Callable[[], MovieUnitOfWork],
        provider: IProviderService,
        degradation_coefficient: float,
    ) -> None:
        self._uow_factory = uow_factory
        self._provider = provider
        self._degradation_coefficient = degradation_coefficient

    async def execute(self, command: UpdateSourcesCommand) -> None:
        try:
            provider_movies = await self._provider.get_movies()
        except ProviderError:
            raise

        found_ids = {pm.movie_id for pm in provider_movies}

        async with self._uow_factory() as uow:
            sources = await uow.movie_source.get_by_provider()
            source_map = {s.provider_movie_id: s for s in sources}

            active_amount = sum(1 for s in source_map.values() if s.is_active)
            if len(provider_movies) < active_amount * self._degradation_coefficient:
                raise PartialContentError

            for source in source_map.values():
                if source.provider_movie_id not in found_ids:
                    source.mark_not_found()

            for provider_movie in provider_movies:
                if provider_movie.movie_id not in source_map:
                    source = MovieSource.create(
                        provider_movie_id=provider_movie.movie_id,
                        data=MovieData(
                            key=provider_movie.data.key,
                            translation_title=provider_movie.data.translation_title,
                            iframe_url=provider_movie.data.iframe_url,
                        ),
                    )
                    source_map[provider_movie.movie_id] = source
                else:
                    source = source_map[provider_movie.movie_id]
                    source.mark_found()
                    source.update_data(provider_movie.data)

            await uow.movie_source.save_many(source_map.values())
            await uow.commit()

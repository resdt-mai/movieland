from typing import Callable

from movie_source.domain.entities import MovieSource
from shared.application.unit_of_work import MovieUnitOfWork

from .commands import UpdateSourcesCommand
from .dto import UpdateReport
from .errors import PartialContentError, ProviderError
from .services import IProviderService


class UpdateSourcesHandler:

    def __init__(
        self,
        uow_factory: Callable[[], MovieUnitOfWork],
        provider: IProviderService,
    ) -> None:
        self._uow_factory = uow_factory
        self._provider = provider

    async def execute(self, command: UpdateSourcesCommand) -> UpdateReport:
        try:
            provider_movies = await self._provider.get_movies()
        except ProviderError:
            raise

        found_ids = {pm.movie_id for pm in provider_movies}

        async with self._uow_factory() as uow:
            sources = await uow.movie_source.get_by_provider()
            source_map = {s.provider_movie_id: s for s in sources}

            active_amount = sum(1 for s in source_map.values() if s.is_active)
            if len(provider_movies) < active_amount * command.degradation_coefficient:
                raise PartialContentError

            deactivated_count = 0
            for source in source_map.values():
                if source.provider_movie_id not in found_ids:
                    source.deactivate()
                    deactivated_count += 1

            added_count = 0
            activated_count = 0
            for provider_movie in provider_movies:
                if provider_movie.movie_id not in source_map:
                    source = MovieSource.create(
                        key=provider_movie.key,
                        provider_movie_id=provider_movie.movie_id,
                    )
                    source_map[provider_movie.movie_id] = source
                    added_count += 1
                else:
                    source = source_map[provider_movie.movie_id]
                    if source.key != provider_movie.key or not source.is_active:
                        source.update_key(provider_movie.key)
                        source.activate()
                        activated_count += 1

            await uow.movie_source.save_many(source_map.values())
            await uow.commit()

        return UpdateReport(
            got_from_provider=len(provider_movies),
            active_before=active_amount,
            active_after=sum(1 for s in source_map.values() if s.is_active),
            added=added_count,
            activated=activated_count,
            deactivated=deactivated_count,
        )

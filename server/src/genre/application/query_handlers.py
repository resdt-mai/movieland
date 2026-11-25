from typing import Callable

from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.domain.value_objects import GenreId
from shared.infrastructure.persistence.tables import (
    GenresTable,
    TitleGenresTable,
    VideoSourcesTable,
)

from .dto import GenreDto
from .queries import ActiveGenresQuery


class ActiveGenresHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session_factory = session_factory

    async def execute(self, query: ActiveGenresQuery) -> list[GenreDto]:
        session = self._session_factory()

        has_watchable_movie = (
            exists()
            .where(
                TitleGenresTable.genre_id == GenresTable.id,
                VideoSourcesTable.movie_id == TitleGenresTable.movie_id,
                VideoSourcesTable.is_active.is_(True),
            )
            .correlate(GenresTable)
        )

        stmt = (
            select(GenresTable.id, GenresTable.name)
            .where(has_watchable_movie)
            .order_by(GenresTable.name)
        )
        result = await session.execute(stmt)

        return [
            GenreDto(id=GenreId(str(genre_id)), name=name)
            for genre_id, name in result.all()
        ]

from typing import Callable

from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.domain.value_objects import GenreId
from shared.infrastructure.persistence.tables import (
    GenresTable,
    MovieGenresTable,
    MovieSourcesTable,
)

from .dto import GenreDto
from .queries import ActiveGenresQuery


class ActiveGenresHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: ActiveGenresQuery) -> list[GenreDto]:
        has_watchable_movie = (
            exists()
            .where(
                MovieGenresTable.genre_id == GenresTable.id,
                MovieSourcesTable.movie_id == MovieGenresTable.movie_id,
                MovieSourcesTable.is_active.is_(True),
            )
            .correlate(GenresTable)
        )

        stmt = (
            select(GenresTable.id, GenresTable.name)
            .where(has_watchable_movie)
            .order_by(GenresTable.name)
        )
        result = await self._session.execute(stmt)

        return [
            GenreDto(id=GenreId(str(genre_id)), name=name)
            for genre_id, name in result.all()
        ]

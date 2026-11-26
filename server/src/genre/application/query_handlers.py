from typing import Callable

from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.domain.value_objects import GenreId
from shared.infrastructure.persistence.tables import (
    GenresTable,
    TitleGenresTable,
    TitlesTable,
    VideoSourcesTable,
)
from title.domain.value_objects import TitleType

from .dto import GenreDto
from .queries import ActiveGenresQuery

_MOVIE_TYPE = TitleType.MOVIE.value


class ActiveGenresHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session_factory = session_factory

    async def execute(self, query: ActiveGenresQuery) -> list[GenreDto]:
        async with self._session_factory() as session:
            has_watchable_movie = (
                exists()
                .where(
                    TitleGenresTable.genre_id == GenresTable.id,
                    TitlesTable.id == TitleGenresTable.title_id,
                    TitlesTable.title_type == _MOVIE_TYPE,
                    VideoSourcesTable.title_id == TitleGenresTable.title_id,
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

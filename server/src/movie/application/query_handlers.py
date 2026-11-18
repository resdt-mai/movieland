from typing import Callable, Optional

from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.domain.value_objects import MovieId
from shared.infrastructure.persistence.tables import MovieSourcesTable, MoviesTable

from .dto import Movie, MovieCard
from .queries import MovieCardsQuery, MovieQuery


class MovieCardsHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: MovieCardsQuery) -> list[MovieCard]:
        has_active_source = (
            exists()
            .where(
                MovieSourcesTable.movie_id == MoviesTable.id,
                MovieSourcesTable.is_active.is_(True),
            )
            .correlate(MoviesTable)
        )

        stmt = (
            select(MoviesTable.title, MoviesTable.poster_path)
            .where(has_active_source)
            .order_by(MoviesTable.title, MoviesTable.id)
            .limit(query.page_size)
            .offset((query.page - 1) * query.page_size)
        )

        result = await self._session.execute(stmt)

        return [
            MovieCard(title=title, poster_path=poster_path)
            for title, poster_path in result.all()
        ]


class MovieHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: MovieQuery) -> Optional[Movie]:
        has_active_source = (
            exists()
            .where(
                MovieSourcesTable.movie_id == MoviesTable.id,
                MovieSourcesTable.is_active.is_(True),
            )
            .correlate(MoviesTable)
        )

        stmt = select(
            MoviesTable.id,
            MoviesTable.title,
            MoviesTable.original_title,
            MoviesTable.overview,
            MoviesTable.poster_path,
        ).where(
            MoviesTable.id == query.movie_id.value,
            has_active_source,
        )

        row = (await self._session.execute(stmt)).one_or_none()

        if row is None:
            return None

        return Movie(
            id=MovieId(row.id),
            title=row.title,
            original_title=row.original_title,
            overview=row.overview,
            poster_path=row.poster_path,
        )

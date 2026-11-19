from typing import Callable, Optional

from sqlalchemy import exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.domain.value_objects import MovieId
from shared.infrastructure.persistence.tables import MovieSourcesTable, MoviesTable

from .dto import Hero, MovieCard, MovieCardsPaginationResult, MovieDetails
from .queries import HeroQuery, MovieCardsQuery, MovieQuery, TopNQuery


class MovieCardsHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: MovieCardsQuery) -> MovieCardsPaginationResult:
        has_active_source = (
            exists()
            .where(
                MovieSourcesTable.movie_id == MoviesTable.id,
                MovieSourcesTable.is_active.is_(True),
            )
            .correlate(MoviesTable)
        )

        count_stmt = (
            select(func.count()).select_from(MoviesTable).where(has_active_source)
        )

        total_result = await self._session.execute(count_stmt)
        total = total_result.scalar_one()

        stmt = (
            select(MoviesTable.id, MoviesTable.title, MoviesTable.poster_path)
            .where(has_active_source)
            .limit(query.page_size)
            .offset((query.page - 1) * query.page_size)
        )

        result = await self._session.execute(stmt)

        items = [
            MovieCard(movie_id=MovieId(str(id)), title=title, poster_path=poster_path)
            for id, title, poster_path in result.all()
        ]

        return MovieCardsPaginationResult(items=items, total=total)


class MovieHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: MovieQuery) -> Optional[MovieDetails]:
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

        return MovieDetails(
            movie_id=MovieId(str(row.id)),
            title=row.title,
            original_title=row.original_title,
            overview=row.overview,
            poster_path=row.poster_path,
        )


class HeroesHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: HeroQuery) -> list[Hero]:
        has_active_source = (
            exists()
            .where(
                MovieSourcesTable.movie_id == MoviesTable.id,
                MovieSourcesTable.is_active.is_(True),
            )
            .correlate(MoviesTable)
        )

        stmt = (
            select(
                MoviesTable.id,
                MoviesTable.title,
                MoviesTable.original_title,
                MoviesTable.overview,
                MoviesTable.poster_path,
            )
            .where(
                has_active_source,
                MoviesTable.overview.is_not(None),
                MoviesTable.poster_path.is_not(None),
            )
            .limit(query.count)
        )

        result = await self._session.execute(stmt)

        return [
            Hero(
                movie_id=MovieId(str(id)),
                title=title,
                original_title=original_title,
                overview=overview,
                poster_path=poster_path,
            )
            for id, title, original_title, overview, poster_path in result.all()
        ]


class TopNHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: TopNQuery) -> list[MovieCard]:
        has_active_source = (
            exists()
            .where(
                MovieSourcesTable.movie_id == MoviesTable.id,
                MovieSourcesTable.is_active.is_(True),
            )
            .correlate(MoviesTable)
        )

        stmt = (
            select(MoviesTable.id, MoviesTable.title, MoviesTable.poster_path)
            .where(has_active_source)
            .limit(query.n)
        )

        result = await self._session.execute(stmt)

        return [
            MovieCard(movie_id=MovieId(str(id)), title=title, poster_path=poster_path)
            for id, title, poster_path in result.all()
        ]

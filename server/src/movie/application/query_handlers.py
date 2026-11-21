from typing import Callable, Optional

from sqlalchemy import exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.domain.value_objects import MovieId
from shared.infrastructure.persistence.tables import (
    GenresTable,
    MovieGenresTable,
    MovieSourcesTable,
    MoviesTable,
)

from .dto import (
    HeroSlideDto,
    MovieCardDto,
    MovieCardsPaginationResultDto,
    MovieDetailsDto,
    MoviePlayerDto,
)
from .queries import HeroQuery, MovieCardsQuery, MovieQuery, TopNQuery


class MovieCardsHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: MovieCardsQuery) -> MovieCardsPaginationResultDto:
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

        genre_names = (
            select(func.array_agg(GenresTable.name))
            .select_from(MovieGenresTable)
            .join(GenresTable, GenresTable.id == MovieGenresTable.genre_id)
            .where(MovieGenresTable.movie_id == MoviesTable.id)
            .correlate(MoviesTable)
            .scalar_subquery()
        )

        stmt = (
            select(
                MoviesTable.id,
                MoviesTable.title,
                MoviesTable.poster_path,
                MoviesTable.release_date,
                genre_names.label("genres"),
            )
            .where(has_active_source)
            .limit(query.page_size)
            .offset((query.page - 1) * query.page_size)
        )

        result = await self._session.execute(stmt)

        items = [
            MovieCardDto(
                movie_id=MovieId(str(movie_id)),
                title=title,
                poster_path=poster_path,
                year=release_date.year if release_date else None,
                genres=list(genres or []),
            )
            for movie_id, title, poster_path, release_date, genres in result.all()
        ]

        return MovieCardsPaginationResultDto(items=items, total=total)


class HeroesHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: HeroQuery) -> list[HeroSlideDto]:
        has_active_source = (
            exists()
            .where(
                MovieSourcesTable.movie_id == MoviesTable.id,
                MovieSourcesTable.is_active.is_(True),
            )
            .correlate(MoviesTable)
        )

        genre_names = (
            select(func.array_agg(GenresTable.name))
            .select_from(MovieGenresTable)
            .join(GenresTable, GenresTable.id == MovieGenresTable.genre_id)
            .where(MovieGenresTable.movie_id == MoviesTable.id)
            .correlate(MoviesTable)
            .scalar_subquery()
        )

        stmt = (
            select(
                MoviesTable.id,
                MoviesTable.title,
                MoviesTable.overview,
                MoviesTable.poster_path,
                MoviesTable.backdrop_path,
                MoviesTable.release_date,
                genre_names.label("genres"),
            )
            .where(
                has_active_source,
                MoviesTable.overview.is_not(None),
                MoviesTable.poster_path.is_not(None),
                MoviesTable.backdrop_path.is_not(None),
            )
            .limit(query.count)
        )

        result = await self._session.execute(stmt)

        return [
            HeroSlideDto(
                movie_id=MovieId(str(id)),
                title=title,
                overview=overview,
                poster_path=poster_path,
                backdrop_path=backdrop_path,
                year=release_date.year if release_date else None,
                genres=list(genres or []),
            )
            for id, title, overview, poster_path, backdrop_path, release_date, genres in result.all()
        ]


class TopNHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: TopNQuery) -> list[MovieCardDto]:
        has_active_source = (
            exists()
            .where(
                MovieSourcesTable.movie_id == MoviesTable.id,
                MovieSourcesTable.is_active.is_(True),
            )
            .correlate(MoviesTable)
        )

        genre_names = (
            select(func.array_agg(GenresTable.name))
            .select_from(MovieGenresTable)
            .join(GenresTable, GenresTable.id == MovieGenresTable.genre_id)
            .where(MovieGenresTable.movie_id == MoviesTable.id)
            .correlate(MoviesTable)
            .scalar_subquery()
        )

        stmt = (
            select(
                MoviesTable.id,
                MoviesTable.title,
                MoviesTable.poster_path,
                MoviesTable.release_date,
                genre_names.label("genres"),
            )
            .where(has_active_source)
            .limit(query.n)
        )

        result = await self._session.execute(stmt)

        return [
            MovieCardDto(
                movie_id=MovieId(str(movie_id)),
                title=title,
                poster_path=poster_path,
                year=release_date.year if release_date else None,
                genres=list(genres or []),
            )
            for movie_id, title, poster_path, release_date, genres in result.all()
        ]


class MovieHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: MovieQuery) -> Optional[MovieDetailsDto]:
        genre_names = (
            select(func.array_agg(GenresTable.name))
            .select_from(MovieGenresTable)
            .join(GenresTable, GenresTable.id == MovieGenresTable.genre_id)
            .where(MovieGenresTable.movie_id == MoviesTable.id)
            .correlate(MoviesTable)
            .scalar_subquery()
        )

        movie_stmt = select(
            MoviesTable.id,
            MoviesTable.title,
            MoviesTable.original_title,
            MoviesTable.overview,
            MoviesTable.poster_path,
            MoviesTable.backdrop_path,
            MoviesTable.release_date,
            genre_names.label("genres"),
            MoviesTable.is_adult,
            MoviesTable.budget,
            MoviesTable.revenue,
            MoviesTable.popularity,
            MoviesTable.vote_average,
            MoviesTable.vote_count,
            MoviesTable.runtime,
        ).where(
            MoviesTable.id == query.movie_id.value,
            exists().where(
                MovieSourcesTable.movie_id == MoviesTable.id,
                MovieSourcesTable.is_active.is_(True),
            ),
        )

        row = (await self._session.execute(movie_stmt)).one_or_none()

        if row is None:
            return None

        players_stmt = select(
            MovieSourcesTable.translation_title,
            MovieSourcesTable.iframe_url,
        ).where(
            MovieSourcesTable.movie_id == query.movie_id.value,
            MovieSourcesTable.is_active.is_(True),
            MovieSourcesTable.iframe_url.is_not(None),
        )

        player_rows = (await self._session.execute(players_stmt)).all()

        return MovieDetailsDto(
            movie_id=MovieId(str(row.id)),
            title=row.title,
            original_title=row.original_title,
            overview=row.overview,
            poster_path=row.poster_path,
            backdrop_path=row.backdrop_path,
            year=row.release_date.year if row.release_date else None,
            genres=list(row.genres or []),
            is_adult=row.is_adult,
            budget=row.budget,
            revenue=row.revenue,
            popularity=row.popularity,
            vote_average=row.vote_average,
            vote_count=row.vote_count,
            runtime=row.runtime,
            players=[
                MoviePlayerDto(
                    title=player.translation_title,
                    iframe_url=player.iframe_url,
                )
                for player in player_rows
            ],
        )

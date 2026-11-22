from typing import Callable, Optional, Sequence
from uuid import UUID

from sqlalchemy import ColumnElement, exists, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.domain.value_objects import GenreId, MovieId
from shared.infrastructure.persistence.tables import (
    GenresTable,
    MovieGenresTable,
    MovieSourcesTable,
    MoviesTable,
)

from .dto import (
    GenreDto,
    HeroSlideDto,
    MovieCardDto,
    MovieCardsPaginationResultDto,
    MovieDetailsDto,
    MoviePlayerDto,
)
from .queries import HeroQuery, MovieCardsQuery, MovieQuery, SearchQuery, TopNQuery


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _has_active_source() -> ColumnElement[bool]:
    return (
        exists()
        .where(
            MovieSourcesTable.movie_id == MoviesTable.id,
            MovieSourcesTable.is_active.is_(True),
        )
        .correlate(MoviesTable)
    )


def _has_genre(genre_id: UUID) -> ColumnElement[bool]:
    return (
        exists()
        .where(
            MovieGenresTable.movie_id == MoviesTable.id,
            MovieGenresTable.genre_id == genre_id,
        )
        .correlate(MoviesTable)
    )


async def _get_genres_by_movie(
    session: AsyncSession,
    movie_ids: Sequence[UUID],
) -> dict[UUID, list[GenreDto]]:
    if not movie_ids:
        return {}

    stmt = (
        select(MovieGenresTable.movie_id, GenresTable.id, GenresTable.name)
        .select_from(MovieGenresTable)
        .join(GenresTable, GenresTable.id == MovieGenresTable.genre_id)
        .where(MovieGenresTable.movie_id.in_(movie_ids))
        .order_by(MovieGenresTable.movie_id, GenresTable.name)
    )
    result = await session.execute(stmt)

    grouped: dict[UUID, list[GenreDto]] = {}
    for movie_id, genre_id, name in result:
        grouped.setdefault(movie_id, []).append(
            GenreDto(id=GenreId(str(genre_id)), name=name)
        )

    return grouped


class MovieCardsHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: MovieCardsQuery) -> MovieCardsPaginationResultDto:
        conditions: list[ColumnElement[bool]] = [_has_active_source()]
        if query.genre_id is not None:
            conditions.append(_has_genre(UUID(query.genre_id.value)))

        count_stmt = select(func.count()).select_from(MoviesTable).where(*conditions)
        total = (await self._session.execute(count_stmt)).scalar_one()

        stmt = (
            select(
                MoviesTable.id,
                MoviesTable.title,
                MoviesTable.poster_path,
                MoviesTable.release_date,
            )
            .where(*conditions)
            .order_by(MoviesTable.popularity.desc().nulls_last(), MoviesTable.id)
            .limit(query.page_size)
            .offset((query.page - 1) * query.page_size)
        )
        movie_rows = (await self._session.execute(stmt)).all()

        movie_ids = [movie_id for movie_id, *_ in movie_rows]
        genres_by_movie = await _get_genres_by_movie(self._session, movie_ids)

        items = [
            MovieCardDto(
                movie_id=MovieId(str(movie_id)),
                title=title,
                poster_path=poster_path,
                year=release_date.year if release_date else None,
                genres=genres_by_movie.get(movie_id, []),
            )
            for movie_id, title, poster_path, release_date in movie_rows
        ]

        return MovieCardsPaginationResultDto(items=items, total=total)


class HeroesHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: HeroQuery) -> list[HeroSlideDto]:
        stmt = (
            select(
                MoviesTable.id,
                MoviesTable.title,
                MoviesTable.overview,
                MoviesTable.poster_path,
                MoviesTable.backdrop_path,
                MoviesTable.release_date,
            )
            .where(
                _has_active_source(),
                MoviesTable.overview.is_not(None),
                MoviesTable.poster_path.is_not(None),
                MoviesTable.backdrop_path.is_not(None),
            )
            .order_by(MoviesTable.popularity.desc().nulls_last(), MoviesTable.id)
            .limit(query.count)
        )

        movie_rows = (await self._session.execute(stmt)).all()

        movie_ids = [movie_id for movie_id, *_ in movie_rows]
        genres_by_movie = await _get_genres_by_movie(self._session, movie_ids)

        return [
            HeroSlideDto(
                movie_id=MovieId(str(movie_id)),
                title=title,
                overview=overview,
                poster_path=poster_path,
                backdrop_path=backdrop_path,
                year=release_date.year if release_date else None,
                genres=genres_by_movie.get(movie_id, []),
            )
            for movie_id, title, overview, poster_path, backdrop_path, release_date in movie_rows
        ]


class TopNHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: TopNQuery) -> list[MovieCardDto]:
        stmt = (
            select(
                MoviesTable.id,
                MoviesTable.title,
                MoviesTable.poster_path,
                MoviesTable.release_date,
            )
            .where(_has_active_source())
            .order_by(MoviesTable.popularity.desc().nulls_last(), MoviesTable.id)
            .limit(query.n)
        )

        movie_rows = (await self._session.execute(stmt)).all()

        movie_ids = [movie_id for movie_id, *_ in movie_rows]
        genres_by_movie = await _get_genres_by_movie(self._session, movie_ids)

        return [
            MovieCardDto(
                movie_id=MovieId(str(movie_id)),
                title=title,
                poster_path=poster_path,
                year=release_date.year if release_date else None,
                genres=genres_by_movie.get(movie_id, []),
            )
            for movie_id, title, poster_path, release_date in movie_rows
        ]


class MovieHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: MovieQuery) -> Optional[MovieDetailsDto]:
        movie_stmt = select(
            MoviesTable.id,
            MoviesTable.title,
            MoviesTable.original_title,
            MoviesTable.overview,
            MoviesTable.poster_path,
            MoviesTable.backdrop_path,
            MoviesTable.release_date,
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

        movie_id = row.id
        genres_by_movie = await _get_genres_by_movie(self._session, [movie_id])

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
            genres=genres_by_movie.get(movie_id, []),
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


class SearchHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session = session_factory()

    async def execute(self, query: SearchQuery) -> list[MovieCardDto]:
        request = query.request
        pattern = f"%{_escape_like(request)}%"

        matches = or_(
            MoviesTable.title.ilike(pattern, escape="\\"),
            MoviesTable.original_title.ilike(pattern, escape="\\"),
            MoviesTable.title.op("%")(request),
            MoviesTable.original_title.op("%")(request),
        )

        score = func.greatest(
            func.similarity(MoviesTable.title, request),
            func.similarity(MoviesTable.original_title, request),
        )

        stmt = (
            select(
                MoviesTable.id,
                MoviesTable.title,
                MoviesTable.poster_path,
                MoviesTable.release_date,
            )
            .where(_has_active_source(), matches)
            .order_by(
                score.desc(),
                MoviesTable.popularity.desc().nulls_last(),
                MoviesTable.id,
            )
            .limit(query.response_size)
        )
        movie_rows = (await self._session.execute(stmt)).all()

        movie_ids = [movie_id for movie_id, *_ in movie_rows]
        genres_by_movie = await _get_genres_by_movie(self._session, movie_ids)

        return [
            MovieCardDto(
                movie_id=MovieId(str(movie_id)),
                title=title,
                poster_path=poster_path,
                year=release_date.year if release_date else None,
                genres=genres_by_movie.get(movie_id, []),
            )
            for movie_id, title, poster_path, release_date in movie_rows
        ]

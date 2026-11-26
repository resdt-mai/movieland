from typing import Callable, Optional, Sequence
from uuid import UUID

from sqlalchemy import ColumnElement, and_, exists, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.domain.value_objects import GenreId, TitleId
from shared.infrastructure.persistence.tables import (
    GenresTable,
    TitleGenresTable,
    TitlesTable,
    VideoSourcesTable,
)
from title.domain.value_objects import TitleType

from .dto import (
    GenreDto,
    HeroSlideDto,
    PlayerDto,
    TitleCardDto,
    TitleCardsPaginationResultDto,
    TitleDetailsDto,
)
from .queries import HeroQuery, SearchQuery, TitleCardsQuery, TitleQuery, TopNQuery

_MOVIE_TYPE = TitleType.MOVIE.value


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _has_active_source() -> ColumnElement[bool]:
    return and_(
        TitlesTable.title_type == _MOVIE_TYPE,
        exists()
        .where(
            VideoSourcesTable.title_id == TitlesTable.id,
            VideoSourcesTable.is_active.is_(True),
        )
        .correlate(TitlesTable),
    )


def _has_genre(genre_id: UUID) -> ColumnElement[bool]:
    return (
        exists()
        .where(
            TitleGenresTable.title_id == TitlesTable.id,
            TitleGenresTable.genre_id == genre_id,
        )
        .correlate(TitlesTable)
    )


async def _get_genres_by_title(
    session: AsyncSession,
    title_ids: Sequence[UUID],
) -> dict[UUID, list[GenreDto]]:
    if not title_ids:
        return {}

    stmt = (
        select(TitleGenresTable.title_id, GenresTable.id, GenresTable.name)
        .select_from(TitleGenresTable)
        .join(GenresTable, GenresTable.id == TitleGenresTable.genre_id)
        .where(TitleGenresTable.title_id.in_(title_ids))
        .order_by(TitleGenresTable.title_id, GenresTable.name)
    )
    result = await session.execute(stmt)

    grouped: dict[UUID, list[GenreDto]] = {}
    for title_id, genre_id, name in result:
        grouped.setdefault(title_id, []).append(
            GenreDto(id=GenreId(str(genre_id)), name=name)
        )

    return grouped


class TitleCardsHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session_factory = session_factory

    async def execute(self, query: TitleCardsQuery) -> TitleCardsPaginationResultDto:
        async with self._session_factory() as session:
            conditions: list[ColumnElement[bool]] = [_has_active_source()]
            if query.genre_id is not None:
                conditions.append(_has_genre(UUID(query.genre_id.value)))

            count_stmt = (
                select(func.count()).select_from(TitlesTable).where(*conditions)
            )
            total = (await session.execute(count_stmt)).scalar_one()

            stmt = (
                select(
                    TitlesTable.id,
                    TitlesTable.name,
                    TitlesTable.poster_path,
                    TitlesTable.release_date,
                )
                .where(*conditions)
                .order_by(TitlesTable.popularity.desc().nulls_last(), TitlesTable.id)
                .limit(query.page_size)
                .offset((query.page - 1) * query.page_size)
            )
            movie_rows = (await session.execute(stmt)).all()

            title_ids = [title_id for title_id, *_ in movie_rows]
            genres_by_movie = await _get_genres_by_title(session, title_ids)

            items = [
                TitleCardDto(
                    title_id=TitleId(str(title_id)),
                    name=title,
                    poster_path=poster_path,
                    year=release_date.year if release_date else None,
                    genres=genres_by_movie.get(title_id, []),
                )
                for title_id, title, poster_path, release_date in movie_rows
            ]

            return TitleCardsPaginationResultDto(items=items, total=total)


class HeroesHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session_factory = session_factory

    async def execute(self, query: HeroQuery) -> list[HeroSlideDto]:
        async with self._session_factory() as session:
            stmt = (
                select(
                    TitlesTable.id,
                    TitlesTable.name,
                    TitlesTable.overview,
                    TitlesTable.poster_path,
                    TitlesTable.backdrop_path,
                    TitlesTable.release_date,
                )
                .where(
                    _has_active_source(),
                    TitlesTable.overview.is_not(None),
                    TitlesTable.poster_path.is_not(None),
                    TitlesTable.backdrop_path.is_not(None),
                )
                .order_by(TitlesTable.popularity.desc().nulls_last(), TitlesTable.id)
                .limit(query.count)
            )

            movie_rows = (await session.execute(stmt)).all()

            title_ids = [title_id for title_id, *_ in movie_rows]
            genres_by_movie = await _get_genres_by_title(session, title_ids)

            return [
                HeroSlideDto(
                    title_id=TitleId(str(title_id)),
                    name=title,
                    overview=overview,
                    poster_path=poster_path,
                    backdrop_path=backdrop_path,
                    year=release_date.year if release_date else None,
                    genres=genres_by_movie.get(title_id, []),
                )
                for title_id, title, overview, poster_path, backdrop_path, release_date in movie_rows
            ]


class TopNHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session_factory = session_factory

    async def execute(self, query: TopNQuery) -> list[TitleCardDto]:
        async with self._session_factory() as session:
            stmt = (
                select(
                    TitlesTable.id,
                    TitlesTable.name,
                    TitlesTable.poster_path,
                    TitlesTable.release_date,
                )
                .where(_has_active_source())
                .order_by(TitlesTable.popularity.desc().nulls_last(), TitlesTable.id)
                .limit(query.n)
            )

            movie_rows = (await session.execute(stmt)).all()

            title_ids = [title_id for title_id, *_ in movie_rows]
            genres_by_movie = await _get_genres_by_title(session, title_ids)

            return [
                TitleCardDto(
                    title_id=TitleId(str(title_id)),
                    name=title,
                    poster_path=poster_path,
                    year=release_date.year if release_date else None,
                    genres=genres_by_movie.get(title_id, []),
                )
                for title_id, title, poster_path, release_date in movie_rows
            ]


class TitleHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session_factory = session_factory

    async def execute(self, query: TitleQuery) -> Optional[TitleDetailsDto]:
        async with self._session_factory() as session:
            movie_stmt = select(
                TitlesTable.id,
                TitlesTable.name,
                TitlesTable.original_name,
                TitlesTable.overview,
                TitlesTable.poster_path,
                TitlesTable.backdrop_path,
                TitlesTable.release_date,
                TitlesTable.is_adult,
                TitlesTable.budget,
                TitlesTable.revenue,
                TitlesTable.popularity,
                TitlesTable.vote_average,
                TitlesTable.vote_count,
                TitlesTable.runtime,
            ).where(TitlesTable.id == query.title_id.value, _has_active_source())

            row = (await session.execute(movie_stmt)).one_or_none()

            if row is None:
                return None

            title_id = row.id
            genres_by_movie = await _get_genres_by_title(session, [title_id])

            players_stmt = select(
                VideoSourcesTable.translation_title,
                VideoSourcesTable.iframe_url,
            ).where(
                VideoSourcesTable.title_id == query.title_id.value,
                VideoSourcesTable.is_active.is_(True),
            )

            player_rows = (await session.execute(players_stmt)).all()

            return TitleDetailsDto(
                title_id=TitleId(str(row.id)),
                name=row.name,
                original_name=row.original_name,
                overview=row.overview,
                poster_path=row.poster_path,
                backdrop_path=row.backdrop_path,
                year=row.release_date.year if row.release_date else None,
                genres=genres_by_movie.get(title_id, []),
                is_adult=row.is_adult,
                budget=row.budget,
                revenue=row.revenue,
                popularity=row.popularity,
                vote_average=row.vote_average,
                vote_count=row.vote_count,
                runtime=row.runtime,
                players=[
                    PlayerDto(
                        title=player.translation_title,
                        iframe_url=player.iframe_url,
                    )
                    for player in player_rows
                ],
            )


class SearchHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session_factory = session_factory

    async def execute(self, query: SearchQuery) -> list[TitleCardDto]:
        async with self._session_factory() as session:
            request = query.request
            pattern = f"%{_escape_like(request)}%"

            matches = or_(
                TitlesTable.name.ilike(pattern, escape="\\"),
                TitlesTable.original_name.ilike(pattern, escape="\\"),
                TitlesTable.name.op("%")(request),
                TitlesTable.original_name.op("%")(request),
            )

            score = func.greatest(
                func.similarity(TitlesTable.name, request),
                func.similarity(TitlesTable.original_name, request),
            )

            stmt = (
                select(
                    TitlesTable.id,
                    TitlesTable.name,
                    TitlesTable.poster_path,
                    TitlesTable.release_date,
                )
                .where(_has_active_source(), matches)
                .order_by(
                    score.desc(),
                    TitlesTable.popularity.desc().nulls_last(),
                    TitlesTable.id,
                )
                .limit(query.response_size)
            )
            movie_rows = (await session.execute(stmt)).all()

            title_ids = [title_id for title_id, *_ in movie_rows]
            genres_by_movie = await _get_genres_by_title(session, title_ids)

            return [
                TitleCardDto(
                    title_id=TitleId(str(title_id)),
                    name=title,
                    poster_path=poster_path,
                    year=release_date.year if release_date else None,
                    genres=genres_by_movie.get(title_id, []),
                )
                for title_id, title, poster_path, release_date in movie_rows
            ]

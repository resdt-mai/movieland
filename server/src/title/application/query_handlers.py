from typing import Any, Callable, Optional, Sequence
from uuid import UUID

from sqlalchemy import ColumnElement, exists, func, or_, select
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
    MovieDetailsDto,
    PlayerDto,
    TitleCardDto,
    TitleCardsPaginationResultDto,
)
from .queries import HeroQuery, MovieQuery, SearchQuery, TitleCardsQuery, TopNQuery


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _has_active_source() -> ColumnElement[bool]:
    return (
        exists()
        .where(
            VideoSourcesTable.title_id == TitlesTable.id,
            VideoSourcesTable.is_active.is_(True),
        )
        .correlate(TitlesTable)
    )


def _visible_titles(
    title_type: Optional[TitleType] = None,
) -> list[ColumnElement[bool]]:
    conditions = [_has_active_source()]
    if title_type is not None:
        conditions.append(TitlesTable.title_type == title_type.value)
    return conditions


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


def _to_card(row: Any, genres: dict[UUID, list[GenreDto]]) -> TitleCardDto:
    return TitleCardDto(
        title_id=TitleId(str(row.id)),
        title_type=TitleType(row.title_type),
        name=row.name,
        poster_path=row.poster_path,
        year=row.release_date.year if row.release_date else None,
        genres=genres.get(row.id, []),
    )


class TitleCardsHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session_factory = session_factory

    async def execute(self, query: TitleCardsQuery) -> TitleCardsPaginationResultDto:
        async with self._session_factory() as session:
            conditions = _visible_titles(query.title_type)
            if query.genre_id is not None:
                conditions.append(_has_genre(UUID(query.genre_id.value)))

            count_stmt = (
                select(func.count()).select_from(TitlesTable).where(*conditions)
            )
            total = (await session.execute(count_stmt)).scalar_one()

            stmt = (
                select(
                    TitlesTable.id,
                    TitlesTable.title_type,
                    TitlesTable.name,
                    TitlesTable.poster_path,
                    TitlesTable.release_date,
                )
                .where(*conditions)
                .order_by(TitlesTable.popularity.desc().nulls_last(), TitlesTable.id)
                .limit(query.page_size)
                .offset((query.page - 1) * query.page_size)
            )
            rows = (await session.execute(stmt)).all()

            genres = await _get_genres_by_title(session, [row.id for row in rows])

            return TitleCardsPaginationResultDto(
                items=[_to_card(row, genres) for row in rows],
                total=total,
            )


class HeroesHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session_factory = session_factory

    async def execute(self, query: HeroQuery) -> list[HeroSlideDto]:
        async with self._session_factory() as session:
            stmt = (
                select(
                    TitlesTable.id,
                    TitlesTable.title_type,
                    TitlesTable.name,
                    TitlesTable.overview,
                    TitlesTable.poster_path,
                    TitlesTable.backdrop_path,
                    TitlesTable.release_date,
                )
                .where(
                    *_visible_titles(query.title_type),
                    TitlesTable.overview.is_not(None),
                    TitlesTable.poster_path.is_not(None),
                    TitlesTable.backdrop_path.is_not(None),
                )
                .order_by(TitlesTable.popularity.desc().nulls_last(), TitlesTable.id)
                .limit(query.count)
            )
            rows = (await session.execute(stmt)).all()

            genres = await _get_genres_by_title(session, [row.id for row in rows])

            return [
                HeroSlideDto(
                    title_id=TitleId(str(row.id)),
                    title_type=TitleType(row.title_type),
                    name=row.name,
                    overview=row.overview,
                    poster_path=row.poster_path,
                    backdrop_path=row.backdrop_path,
                    year=row.release_date.year if row.release_date else None,
                    genres=genres.get(row.id, []),
                )
                for row in rows
            ]


class TopNHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session_factory = session_factory

    async def execute(self, query: TopNQuery) -> list[TitleCardDto]:
        async with self._session_factory() as session:
            stmt = (
                select(
                    TitlesTable.id,
                    TitlesTable.title_type,
                    TitlesTable.name,
                    TitlesTable.poster_path,
                    TitlesTable.release_date,
                )
                .where(*_visible_titles(query.title_type))
                .order_by(TitlesTable.popularity.desc().nulls_last(), TitlesTable.id)
                .limit(query.n)
            )
            rows = (await session.execute(stmt)).all()

            genres = await _get_genres_by_title(session, [row.id for row in rows])

            return [_to_card(row, genres) for row in rows]


class MovieHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session_factory = session_factory

    async def execute(self, query: MovieQuery) -> Optional[MovieDetailsDto]:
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
            ).where(
                TitlesTable.id == UUID(query.movie_id.value),
                *_visible_titles(TitleType.MOVIE),
            )

            row = (await session.execute(movie_stmt)).one_or_none()

            if row is None:
                return None

            genres = await _get_genres_by_title(session, [row.id])

            players_stmt = select(
                VideoSourcesTable.translation_title,
                VideoSourcesTable.iframe_url,
            ).where(
                VideoSourcesTable.title_id == row.id,
                VideoSourcesTable.is_active.is_(True),
            )
            player_rows = (await session.execute(players_stmt)).all()

            return MovieDetailsDto(
                title_id=TitleId(str(row.id)),
                name=row.name,
                original_name=row.original_name,
                overview=row.overview,
                poster_path=row.poster_path,
                backdrop_path=row.backdrop_path,
                year=row.release_date.year if row.release_date else None,
                genres=genres.get(row.id, []),
                is_adult=row.is_adult,
                budget=row.budget,
                revenue=row.revenue,
                popularity=row.popularity,
                vote_average=row.vote_average,
                vote_count=row.vote_count,
                runtime=row.runtime,
                players=[
                    PlayerDto(
                        translation_title=player.translation_title,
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
                    TitlesTable.title_type,
                    TitlesTable.name,
                    TitlesTable.poster_path,
                    TitlesTable.release_date,
                )
                .where(*_visible_titles(query.title_type), matches)
                .order_by(
                    score.desc(),
                    TitlesTable.popularity.desc().nulls_last(),
                    TitlesTable.id,
                )
                .limit(query.response_size)
            )
            rows = (await session.execute(stmt)).all()

            genres = await _get_genres_by_title(session, [row.id for row in rows])

            return [_to_card(row, genres) for row in rows]

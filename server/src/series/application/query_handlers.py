from typing import Callable, Optional, Sequence
from uuid import UUID

from sqlalchemy import ColumnElement, and_, exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.domain.value_objects import GenreId, TitleId
from shared.infrastructure.persistence.tables import (
    EpisodesTable,
    GenresTable,
    SeasonsTable,
    TitleGenresTable,
    TitlesTable,
    VideoSourcesTable,
)
from title.application.dto import GenreDto, PlayerDto
from title.domain.value_objects import TitleStatus, TitleType

from .dto import (
    EpisodeDetailsDto,
    EpisodeListItemDto,
    SeasonSummaryDto,
    SeriesDetailsDto,
)
from .queries import EpisodeQuery, SeasonEpisodesQuery, SeriesQuery


def _has_active_source() -> ColumnElement[bool]:
    return (
        exists()
        .where(
            VideoSourcesTable.title_id == TitlesTable.id,
            VideoSourcesTable.is_active.is_(True),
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


class SeriesHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session_factory = session_factory

    async def execute(self, query: SeriesQuery) -> Optional[SeriesDetailsDto]:
        title_uuid = UUID(query.title_id.value)

        async with self._session_factory() as session:
            title_stmt = select(
                TitlesTable.id,
                TitlesTable.name,
                TitlesTable.original_name,
                TitlesTable.overview,
                TitlesTable.poster_path,
                TitlesTable.backdrop_path,
                TitlesTable.release_date,
                TitlesTable.is_adult,
                TitlesTable.status,
                TitlesTable.popularity,
                TitlesTable.vote_average,
                TitlesTable.vote_count,
                TitlesTable.runtime,
            ).where(
                TitlesTable.id == title_uuid,
                TitlesTable.title_type == TitleType.TV_SERIES.value,
                _has_active_source(),
            )
            row = (await session.execute(title_stmt)).one_or_none()
            if row is None:
                return None

            genres = await _get_genres_by_title(session, [title_uuid])

            seasons_stmt = (
                select(
                    VideoSourcesTable.season_number,
                    func.count(VideoSourcesTable.episode_number.distinct()).label(
                        "episode_count"
                    ),
                    SeasonsTable.name,
                    SeasonsTable.poster_path,
                )
                .select_from(VideoSourcesTable)
                .outerjoin(
                    SeasonsTable,
                    and_(
                        SeasonsTable.title_id == VideoSourcesTable.title_id,
                        SeasonsTable.season_number == VideoSourcesTable.season_number,
                    ),
                )
                .where(
                    VideoSourcesTable.title_id == title_uuid,
                    VideoSourcesTable.is_active.is_(True),
                    VideoSourcesTable.season_number.is_not(None),
                )
                .group_by(
                    VideoSourcesTable.season_number,
                    SeasonsTable.name,
                    SeasonsTable.poster_path,
                )
                .order_by(VideoSourcesTable.season_number)
            )
            season_rows = (await session.execute(seasons_stmt)).all()

            return SeriesDetailsDto(
                title_id=TitleId(str(row.id)),
                name=row.name,
                original_name=row.original_name,
                overview=row.overview,
                poster_path=row.poster_path,
                backdrop_path=row.backdrop_path,
                year=row.release_date.year if row.release_date else None,
                genres=genres.get(title_uuid, []),
                is_adult=row.is_adult,
                status=TitleStatus(row.status),
                popularity=row.popularity,
                vote_average=row.vote_average,
                vote_count=row.vote_count,
                runtime=row.runtime,
                seasons=[
                    SeasonSummaryDto(
                        number=season.season_number,
                        episode_count=season.episode_count,
                        name=season.name,
                        poster_path=season.poster_path,
                    )
                    for season in season_rows
                ],
            )


class SeasonEpisodesHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session_factory = session_factory

    async def execute(self, query: SeasonEpisodesQuery) -> list[EpisodeListItemDto]:
        stmt = (
            select(
                VideoSourcesTable.episode_number,
                EpisodesTable.name,
                EpisodesTable.still_path,
                EpisodesTable.air_date,
                EpisodesTable.runtime,
            )
            .select_from(VideoSourcesTable)
            .outerjoin(
                SeasonsTable,
                and_(
                    SeasonsTable.title_id == VideoSourcesTable.title_id,
                    SeasonsTable.season_number == VideoSourcesTable.season_number,
                ),
            )
            .outerjoin(
                EpisodesTable,
                and_(
                    EpisodesTable.season_id == SeasonsTable.id,
                    EpisodesTable.episode_number == VideoSourcesTable.episode_number,
                ),
            )
            .where(
                VideoSourcesTable.title_id == UUID(query.title_id.value),
                VideoSourcesTable.is_active.is_(True),
                VideoSourcesTable.season_number == query.season_number,
            )
            .distinct()
            .order_by(VideoSourcesTable.episode_number)
        )

        async with self._session_factory() as session:
            rows = (await session.execute(stmt)).all()

        return [
            EpisodeListItemDto(
                number=row.episode_number,
                name=row.name,
                still_path=row.still_path,
                air_date=row.air_date,
                runtime=row.runtime,
            )
            for row in rows
            if row.episode_number is not None
        ]


class EpisodeHandler:

    def __init__(self, session_factory: Callable[[], AsyncSession]) -> None:
        self._session_factory = session_factory

    async def execute(self, query: EpisodeQuery) -> Optional[EpisodeDetailsDto]:
        title_uuid = UUID(query.title_id.value)

        players_stmt = (
            select(VideoSourcesTable.translation_title, VideoSourcesTable.iframe_url)
            .where(
                VideoSourcesTable.title_id == title_uuid,
                VideoSourcesTable.is_active.is_(True),
                VideoSourcesTable.season_number == query.season_number,
                VideoSourcesTable.episode_number == query.episode_number,
            )
            .order_by(VideoSourcesTable.translation_title.asc().nulls_last())
        )
        meta_stmt = (
            select(EpisodesTable)
            .join(SeasonsTable, SeasonsTable.id == EpisodesTable.season_id)
            .where(
                SeasonsTable.title_id == title_uuid,
                SeasonsTable.season_number == query.season_number,
                EpisodesTable.episode_number == query.episode_number,
            )
        )

        async with self._session_factory() as session:
            player_rows = (await session.execute(players_stmt)).all()
            if not player_rows:
                return None
            episode = (await session.scalars(meta_stmt)).one_or_none()

        return EpisodeDetailsDto(
            number=query.episode_number,
            name=episode.name if episode else None,
            overview=episode.overview if episode else None,
            still_path=episode.still_path if episode else None,
            air_date=episode.air_date if episode else None,
            runtime=episode.runtime if episode else None,
            players=[
                PlayerDto(translation_title=title, iframe_url=iframe_url)
                for title, iframe_url in player_rows
            ],
        )

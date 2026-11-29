from datetime import datetime, timedelta

from sqlalchemy import and_, exists, not_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from series.application.dto import CandidateDto
from series.application.services import ISeasonCandidateService
from series.domain.value_objects import SeasonKey
from shared.domain.value_objects import TitleId
from shared.infrastructure.persistence.tables import (
    EpisodesTable,
    SeasonsTable,
    TitlesTable,
    VideoSourcesTable,
)
from title.domain.value_objects import TitleStatus, TitleType


class SqlAlchemySeasonCandidateService(ISeasonCandidateService):

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find(
        self,
        now: datetime,
        running_cooldown: timedelta,
        completed_cooldown: timedelta,
    ) -> list[CandidateDto]:
        active_keys = (
            select(VideoSourcesTable.title_id, VideoSourcesTable.season_number)
            .where(
                VideoSourcesTable.is_active.is_(True),
                VideoSourcesTable.title_id.is_not(None),
                VideoSourcesTable.season_number.is_not(None),
            )
            .distinct()
            .subquery("active_keys")
        )

        source = aliased(VideoSourcesTable)
        missing_episode = not_(
            exists()
            .where(
                EpisodesTable.season_id == SeasonsTable.id,
                EpisodesTable.episode_number == source.episode_number,
            )
            .correlate(SeasonsTable, source)
        )
        has_gap = (
            exists()
            .where(
                source.title_id == SeasonsTable.title_id,
                source.season_number == SeasonsTable.season_number,
                source.is_active.is_(True),
                missing_episode,
            )
            .correlate(SeasonsTable)
        )

        is_stale = or_(
            and_(
                TitlesTable.status == TitleStatus.RUNNING.value,
                SeasonsTable.fetched_at <= now - running_cooldown,
            ),
            and_(
                TitlesTable.status == TitleStatus.COMPLETED.value,
                SeasonsTable.fetched_at <= now - completed_cooldown,
            ),
        )

        stmt = (
            select(
                active_keys.c.title_id,
                active_keys.c.season_number,
                TitlesTable.tmdb_id,
            )
            .join(TitlesTable, TitlesTable.id == active_keys.c.title_id)
            .outerjoin(
                SeasonsTable,
                and_(
                    SeasonsTable.title_id == active_keys.c.title_id,
                    SeasonsTable.season_number == active_keys.c.season_number,
                ),
            )
            .where(
                TitlesTable.title_type == TitleType.TV_SERIES.value,
                or_(SeasonsTable.id.is_(None), and_(has_gap, is_stale)),
            )
            .order_by(SeasonsTable.fetched_at.asc().nulls_first())
        )

        rows = (await self._session.execute(stmt)).all()
        return [
            CandidateDto(
                key=SeasonKey(
                    title_id=TitleId(str(row.title_id)),
                    number=row.season_number,
                ),
                tmdb_id=row.tmdb_id,
            )
            for row in rows
        ]

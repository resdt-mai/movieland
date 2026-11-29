import uuid
from collections import defaultdict
from collections.abc import Iterable, Sequence
from itertools import batched
from uuid import UUID

from sqlalchemy import delete, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from series.domain.entities import Season
from series.domain.repository import ISeasonRepository
from series.domain.value_objects import SeasonKey
from shared.domain.value_objects import TitleId
from shared.infrastructure.persistence.tables import EpisodesTable, SeasonsTable

from .mappers import SeasonMapper

_BATCH_SIZE = 1000


class SqlAlchemySeasonRepository(ISeasonRepository):

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_keys(self, keys: Iterable[SeasonKey]) -> list[Season]:
        wanted = set(keys)
        if not wanted:
            return []

        title_ids = {UUID(key.title_id.value) for key in wanted}
        season_rows: list[SeasonsTable] = []
        for chunk in batched(title_ids, _BATCH_SIZE):
            stmt = select(SeasonsTable).where(SeasonsTable.title_id.in_(chunk))
            for row in await self._session.scalars(stmt):
                key = SeasonKey(
                    title_id=TitleId(str(row.title_id)),
                    number=row.season_number,
                )
                if key in wanted:
                    season_rows.append(row)

        episodes_by_season: dict[uuid.UUID, list[EpisodesTable]] = defaultdict(list)
        for chunk in batched([row.id for row in season_rows], _BATCH_SIZE):
            stmt = select(EpisodesTable).where(EpisodesTable.season_id.in_(chunk))
            for episode_row in await self._session.scalars(stmt):
                episodes_by_season[episode_row.season_id].append(episode_row)

        return [
            SeasonMapper.to_domain(row, episodes_by_season.get(row.id, []))
            for row in season_rows
        ]

    async def save_many(self, seasons: Iterable[Season]) -> None:
        for batch in batched(seasons, _BATCH_SIZE):
            await self._upsert_seasons(batch)
            await self._sync_episodes(batch)

    async def _upsert_seasons(self, seasons: Sequence[Season]) -> None:
        stmt = insert(SeasonsTable).values(
            [SeasonMapper.to_row_values(season) for season in seasons]
        )
        excluded = stmt.excluded
        stmt = stmt.on_conflict_do_update(
            index_elements=[SeasonsTable.id],
            set_={
                "status": excluded.status,
                "name": excluded.name,
                "overview": excluded.overview,
                "poster_path": excluded.poster_path,
                "air_date": excluded.air_date,
                "fetched_at": excluded.fetched_at,
            },
            where=or_(
                SeasonsTable.status.is_distinct_from(excluded.status),
                SeasonsTable.name.is_distinct_from(excluded.name),
                SeasonsTable.overview.is_distinct_from(excluded.overview),
                SeasonsTable.poster_path.is_distinct_from(excluded.poster_path),
                SeasonsTable.air_date.is_distinct_from(excluded.air_date),
                SeasonsTable.fetched_at.is_distinct_from(excluded.fetched_at),
            ),
        )
        await self._session.execute(stmt)

    async def _sync_episodes(self, seasons: Sequence[Season]) -> None:
        rows = [
            row for season in seasons for row in SeasonMapper.to_episode_values(season)
        ]
        for chunk in batched(rows, _BATCH_SIZE):
            stmt = insert(EpisodesTable).values(chunk)
            excluded = stmt.excluded
            stmt = stmt.on_conflict_do_update(
                index_elements=[EpisodesTable.season_id, EpisodesTable.episode_number],
                set_={
                    "name": excluded.name,
                    "overview": excluded.overview,
                    "still_path": excluded.still_path,
                    "air_date": excluded.air_date,
                    "runtime": excluded.runtime,
                },
                where=or_(
                    EpisodesTable.name.is_distinct_from(excluded.name),
                    EpisodesTable.overview.is_distinct_from(excluded.overview),
                    EpisodesTable.still_path.is_distinct_from(excluded.still_path),
                    EpisodesTable.air_date.is_distinct_from(excluded.air_date),
                    EpisodesTable.runtime.is_distinct_from(excluded.runtime),
                ),
            )
            await self._session.execute(stmt)

        empty_ids = [UUID(season.id.value) for season in seasons if not season.episodes]
        if empty_ids:
            await self._session.execute(
                delete(EpisodesTable)
                .where(EpisodesTable.season_id.in_(empty_ids))
                .execution_options(synchronize_session=False)
            )

        for season in seasons:
            if not season.episodes:
                continue
            await self._session.execute(
                delete(EpisodesTable)
                .where(
                    EpisodesTable.season_id == UUID(season.id.value),
                    EpisodesTable.episode_number.not_in(
                        [episode.number for episode in season.episodes]
                    ),
                )
                .execution_options(synchronize_session=False)
            )

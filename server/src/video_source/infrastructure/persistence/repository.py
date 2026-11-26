from collections.abc import Iterable
from itertools import batched
from typing import Iterable

from sqlalchemy import Column, MetaData, Table, exists, func, or_, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.schema import CreateTable

from shared.infrastructure.persistence.tables import VideoSourcesTable
from video_source.domain.entities import VideoSource
from video_source.domain.repository import IVideoSourceRepository
from video_source.domain.value_objects import VideoSourceKey

from .mappers import VideoSourceMapper

# 7 params per row: 1000 * 7 << asyncpg limits (32 767)
_BATCH_SIZE = 1000


class SqlAlchemyVideoSourceRepository(IVideoSourceRepository):

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_keys(self, keys: Iterable[VideoSourceKey]) -> list[VideoSource]:
        wanted = set(keys)
        if not wanted:
            return []

        external_ids = {key.external_id.value for key in wanted}

        sources: list[VideoSource] = []
        for chunk in batched(external_ids, _BATCH_SIZE):
            stmt = select(VideoSourcesTable).where(
                VideoSourcesTable.external_id.in_(chunk)
            )
            result = await self._session.scalars(stmt)
            for row in result:
                source = VideoSourceMapper.to_domain(row)
                if source.key in wanted:
                    sources.append(source)

        return sources

    async def count_active_by_provider(self) -> int:
        stmt = (
            select(func.count())
            .select_from(VideoSourcesTable)
            .where(VideoSourcesTable.is_active.is_(True))
        )

        result = await self._session.scalar(stmt)

        return result or 0

    async def get_active_orphans(self) -> list[VideoSource]:
        stmt = select(VideoSourcesTable).where(
            VideoSourcesTable.is_active.is_(True),
            VideoSourcesTable.title_id.is_(None),
        )

        result = await self._session.scalars(stmt)
        return [VideoSourceMapper.to_domain(row) for row in result]

    async def deactivate_except(self, keys: Iterable[VideoSourceKey]) -> None:
        batch_size = 10_000

        keys = iter(keys)
        first_batch = list(next(batched(keys, batch_size), ()))

        if not first_batch:
            stmt = (
                update(VideoSourcesTable)
                .where(VideoSourcesTable.is_active.is_(True))
                .values(is_active=False, updated_at=func.now())
            )

            await self._session.execute(stmt)
            return

        temp_table = Table(
            "tmp_video_source_keys",
            MetaData(),
            Column(
                "external_id",
                VideoSourcesTable.external_id.type,
                nullable=VideoSourcesTable.external_id.nullable,
            ),
            Column(
                "season_number",
                VideoSourcesTable.season_number.type,
                nullable=VideoSourcesTable.season_number.nullable,
            ),
            Column(
                "episode_number",
                VideoSourcesTable.episode_number.type,
                nullable=VideoSourcesTable.episode_number.nullable,
            ),
            prefixes=["TEMPORARY"],
            postgresql_on_commit="DROP",
        )

        await self._session.execute(CreateTable(temp_table, if_not_exists=True))

        def to_row(key: VideoSourceKey) -> dict:
            return {
                "external_id": key.external_id.value,
                "season_number": key.season_number,
                "episode_number": key.episode_number,
            }

        for batch in [first_batch]:
            await self._session.execute(
                insert(temp_table),
                [to_row(key) for key in batch],
            )

        for batch in batched(keys, batch_size):
            await self._session.execute(
                insert(temp_table),
                [to_row(key) for key in batch],
            )

        key_exists = exists(
            select(1)
            .select_from(temp_table)
            .where(
                temp_table.c.external_id == VideoSourcesTable.external_id,
                temp_table.c.season_number.is_not_distinct_from(
                    VideoSourcesTable.season_number
                ),
                temp_table.c.episode_number.is_not_distinct_from(
                    VideoSourcesTable.episode_number
                ),
            )
        )

        stmt = (
            update(VideoSourcesTable)
            .where(VideoSourcesTable.is_active.is_(True), ~key_exists)
            .values(is_active=False, updated_at=func.now())
        )

        await self._session.execute(stmt)

    async def save_many(self, sources: Iterable[VideoSource]) -> None:
        for batch in batched(
            (VideoSourceMapper.to_row_values(s) for s in sources), _BATCH_SIZE
        ):
            stmt = insert(VideoSourcesTable).values(batch)
            excluded = stmt.excluded

            stmt = stmt.on_conflict_do_update(
                index_elements=[
                    VideoSourcesTable.external_id,
                    VideoSourcesTable.season_number,
                    VideoSourcesTable.episode_number,
                ],
                set_={
                    "title_id": excluded.title_id,
                    "imdb_id": excluded.imdb_id,
                    "season_number": excluded.season_number,
                    "episode_number": excluded.episode_number,
                    "translation_title": excluded.translation_title,
                    "iframe_url": excluded.iframe_url,
                    "is_active": excluded.is_active,
                    "mapping_attempted_at": excluded.mapping_attempted_at,
                    "updated_at": func.now(),
                },
                where=or_(
                    VideoSourcesTable.title_id.is_distinct_from(excluded.title_id),
                    VideoSourcesTable.imdb_id.is_distinct_from(excluded.imdb_id),
                    VideoSourcesTable.season_number.is_distinct_from(
                        excluded.season_number
                    ),
                    VideoSourcesTable.episode_number.is_distinct_from(
                        excluded.episode_number
                    ),
                    VideoSourcesTable.translation_title.is_distinct_from(
                        excluded.translation_title
                    ),
                    VideoSourcesTable.iframe_url.is_distinct_from(excluded.iframe_url),
                    VideoSourcesTable.is_active.is_distinct_from(excluded.is_active),
                    VideoSourcesTable.mapping_attempted_at.is_distinct_from(
                        excluded.mapping_attempted_at
                    ),
                ),
            )
            await self._session.execute(stmt)

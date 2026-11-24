from collections.abc import Iterable
from typing import Iterable

from sqlalchemy import func, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from shared.infrastructure.persistence.tables import VideoSourcesTable
from shared.infrastructure.utils import batched
from video_source.domain.entities import VideoSource
from video_source.domain.repository import IVideoSourceRepository

from .mappers import VideoSourceMapper

# 7 params per row: 1000 * 7 << asyncpg limits (32 767)
_BATCH_SIZE = 1000


class SqlAlchemyVideoSourceRepository(IVideoSourceRepository):

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_provider(self) -> list[VideoSource]:
        result = await self._session.scalars(select(VideoSourcesTable))
        return [VideoSourceMapper.to_domain(row) for row in result]

    async def get_active_orphans(self) -> list[VideoSource]:
        stmt = select(VideoSourcesTable).where(
            VideoSourcesTable.is_active.is_(True),
            VideoSourcesTable.movie_id.is_(None),
        )

        result = await self._session.scalars(stmt)
        return [VideoSourceMapper.to_domain(row) for row in result]

    async def save_many(self, sources: Iterable[VideoSource]) -> None:
        for batch in batched(
            (VideoSourceMapper.to_row_values(s) for s in sources), _BATCH_SIZE
        ):
            stmt = insert(VideoSourcesTable).values(batch)
            excluded = stmt.excluded

            stmt = stmt.on_conflict_do_update(
                index_elements=[VideoSourcesTable.provider_movie_id],
                set_={
                    "movie_id": excluded.movie_id,
                    "imdb_id": excluded.imdb_id,
                    "kp_id": excluded.kp_id,
                    "translation_title": excluded.translation_title,
                    "iframe_url": excluded.iframe_url,
                    "is_active": excluded.is_active,
                    "mapping_attempted_at": excluded.mapping_attempted_at,
                    "updated_at": func.now(),
                },
                where=or_(
                    VideoSourcesTable.movie_id.is_distinct_from(excluded.movie_id),
                    VideoSourcesTable.imdb_id.is_distinct_from(excluded.imdb_id),
                    VideoSourcesTable.kp_id.is_distinct_from(excluded.kp_id),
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

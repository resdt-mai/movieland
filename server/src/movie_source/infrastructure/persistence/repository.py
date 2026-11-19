from collections.abc import Iterable, Iterator
from itertools import islice
from typing import Iterable, TypeVar

from sqlalchemy import func, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from movie_source.domain.entities import MovieSource
from movie_source.domain.repository import IMovieSourceRepository
from shared.infrastructure.persistence.tables import MovieSourcesTable

from .mappers import MovieSourceMapper

T = TypeVar("T")

# 7 params per row: 1000 * 7 << asyncpg limits (32 767)
_BATCH_SIZE = 1000


def _batched(items: Iterable[T], size: int) -> Iterator[list[T]]:
    it = iter(items)
    while batch := list(islice(it, size)):
        yield batch


class SqlAlchemyMovieSourceRepository(IMovieSourceRepository):

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_provider(self) -> list[MovieSource]:
        result = await self._session.scalars(select(MovieSourcesTable))
        return [MovieSourceMapper.to_domain(row) for row in result]

    async def get_active_orphans(self) -> list[MovieSource]:
        stmt = select(MovieSourcesTable).where(
            MovieSourcesTable.is_active.is_(True),
            MovieSourcesTable.movie_id.is_(None),
        )

        result = await self._session.scalars(stmt)
        return [MovieSourceMapper.to_domain(row) for row in result]

    async def save_many(self, sources: Iterable[MovieSource]) -> None:
        for batch in _batched(
            (MovieSourceMapper.to_row_values(s) for s in sources), _BATCH_SIZE
        ):
            stmt = insert(MovieSourcesTable).values(batch)
            excluded = stmt.excluded

            stmt = stmt.on_conflict_do_update(
                index_elements=[MovieSourcesTable.provider_movie_id],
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
                    MovieSourcesTable.movie_id.is_distinct_from(excluded.movie_id),
                    MovieSourcesTable.imdb_id.is_distinct_from(excluded.imdb_id),
                    MovieSourcesTable.kp_id.is_distinct_from(excluded.kp_id),
                    MovieSourcesTable.translation_title.is_distinct_from(
                        excluded.translation_title
                    ),
                    MovieSourcesTable.iframe_url.is_distinct_from(excluded.iframe_url),
                    MovieSourcesTable.is_active.is_distinct_from(excluded.is_active),
                    MovieSourcesTable.mapping_attempted_at.is_distinct_from(
                        excluded.mapping_attempted_at
                    ),
                ),
            )
            await self._session.execute(stmt)

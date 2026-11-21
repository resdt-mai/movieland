from collections.abc import Iterable
from itertools import islice
from typing import Iterable, Iterator, TypeVar

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from genre.domain.entities import Genre
from genre.domain.repository import IGenreRepository
from shared.infrastructure.persistence.tables import GenresTable

from .mappers import GenreMapper

# 7 params per row: 1000 * 7 << asyncpg limits (32 767)
_BATCH_SIZE = 1000

T = TypeVar("T")


def _batched(items: Iterable[T], size: int) -> Iterator[list[T]]:
    it = iter(items)
    while batch := list(islice(it, size)):
        yield batch


class SqlAlchemyGenreRepository(IGenreRepository):

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_all(self) -> list[Genre]:
        stmt = select(GenresTable).order_by(GenresTable.name)
        result = await self._session.scalars(stmt)
        return [GenreMapper.to_domain(row) for row in result]

    async def save_many(self, genres: Iterable[Genre]) -> None:
        unique = {genre.source_id.value: genre for genre in genres}

        if not unique:
            return

        for batch in _batched(
            (GenreMapper.to_row(genre) for genre in unique.values()),
            _BATCH_SIZE,
        ):
            stmt = insert(GenresTable).values(batch)
            excluded = stmt.excluded

            stmt = stmt.on_conflict_do_update(
                index_elements=[GenresTable.source_id],
                set_={"name": excluded.name},
                where=GenresTable.name.is_distinct_from(excluded.name),
            )

            await self._session.execute(stmt)

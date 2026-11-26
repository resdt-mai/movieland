from collections import defaultdict
from collections.abc import Iterable
from itertools import batched
from typing import Iterable, Sequence
from uuid import UUID

from sqlalchemy import delete, or_, select, tuple_
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from shared.domain.value_objects import IMDBId
from shared.infrastructure.persistence.tables import TitleGenresTable, TitlesTable
from title.domain.entities import Title
from title.domain.repository import ITitleRepository
from title.domain.value_objects import TitleType

from .mappers import TitleMapper

# 7 params per row: 1000 * 7 << asyncpg limits (32 767)
_BATCH_SIZE = 1000


class SqlAlchemyTitleRepository(ITitleRepository):

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def _to_domain(self, rows: Sequence[TitlesTable]) -> list[Title]:
        genre_ids_by_title = await self._get_genre_ids_by_title(
            [row.id for row in rows]
        )
        return [
            TitleMapper.to_domain(row, genre_ids_by_title.get(row.id, []))
            for row in rows
        ]

    async def get_many_by_tmdb_ids(
        self,
        keys: Iterable[tuple[TitleType, int]],
    ) -> list[Title]:
        unique_keys = {(title_type.value, tmdb_id) for title_type, tmdb_id in keys}

        if not unique_keys:
            return []

        titles: list[Title] = []
        for batch in batched(unique_keys, _BATCH_SIZE):
            stmt = select(TitlesTable).where(
                tuple_(TitlesTable.title_type, TitlesTable.tmdb_id).in_(batch)
            )
            rows = (await self._session.scalars(stmt)).all()
            titles.extend(await self._to_domain(rows))

        return titles

    async def get_many_by_imdb_ids(self, ids: Iterable[IMDBId]) -> list[Title]:
        unique_ids = {id.value for id in ids}

        if not unique_ids:
            return []

        titles: list[Title] = []
        for batch in batched(unique_ids, _BATCH_SIZE):
            stmt = select(TitlesTable).where(TitlesTable.imdb_id.in_(batch))
            rows = (await self._session.scalars(stmt)).all()
            titles.extend(await self._to_domain(rows))

        return titles

    async def _get_genre_ids_by_title(
        self,
        title_ids: Iterable[UUID],
    ) -> dict[UUID, list[UUID]]:
        if not title_ids:
            return {}

        stmt = (
            select(TitleGenresTable.title_id, TitleGenresTable.genre_id)
            .where(TitleGenresTable.title_id.in_(title_ids))
            .order_by(TitleGenresTable.title_id, TitleGenresTable.genre_id)
        )
        result = await self._session.execute(stmt)

        grouped: dict[UUID, list[UUID]] = defaultdict(list)
        for title_id, genre_id in result:
            grouped[title_id].append(genre_id)

        return grouped

    async def save_many(self, titles: Iterable[Title]) -> None:
        unique = {title.imdb_id: title for title in titles}

        for batch in batched(unique.values(), _BATCH_SIZE):
            await self._upsert_titles(batch)
            await self._sync_genres(batch)

    async def _upsert_titles(self, titles: Iterable[Title]) -> None:
        rows = [TitleMapper.to_row(title) for title in titles]
        stmt = insert(TitlesTable).values(rows)
        excluded = stmt.excluded
        stmt = stmt.on_conflict_do_update(
            index_elements=[TitlesTable.imdb_id],
            set_={
                "tmdb_id": excluded.tmdb_id,
                "title_type": excluded.title_type,
                "name": excluded.name,
                "original_name": excluded.original_name,
                "overview": excluded.overview,
                "poster_path": excluded.poster_path,
                "backdrop_path": excluded.backdrop_path,
                "is_adult": excluded.is_adult,
                "budget": excluded.budget,
                "revenue": excluded.revenue,
                "status": excluded.status,
                "popularity": excluded.popularity,
                "vote_average": excluded.vote_average,
                "vote_count": excluded.vote_count,
                "release_date": excluded.release_date,
                "runtime": excluded.runtime,
                "fetched_at": excluded.fetched_at,
            },
            where=or_(
                TitlesTable.tmdb_id.is_distinct_from(excluded.tmdb_id),
                TitlesTable.title_type.is_distinct_from(excluded.title_type),
                TitlesTable.name.is_distinct_from(excluded.name),
                TitlesTable.original_name.is_distinct_from(excluded.original_name),
                TitlesTable.overview.is_distinct_from(excluded.overview),
                TitlesTable.poster_path.is_distinct_from(excluded.poster_path),
                TitlesTable.backdrop_path.is_distinct_from(excluded.backdrop_path),
                TitlesTable.is_adult.is_distinct_from(excluded.is_adult),
                TitlesTable.budget.is_distinct_from(excluded.budget),
                TitlesTable.revenue.is_distinct_from(excluded.revenue),
                TitlesTable.status.is_distinct_from(excluded.status),
                TitlesTable.popularity.is_distinct_from(excluded.popularity),
                TitlesTable.vote_average.is_distinct_from(excluded.vote_average),
                TitlesTable.vote_count.is_distinct_from(excluded.vote_count),
                TitlesTable.release_date.is_distinct_from(excluded.release_date),
                TitlesTable.runtime.is_distinct_from(excluded.runtime),
                TitlesTable.fetched_at.is_distinct_from(excluded.fetched_at),
            ),
        )

        await self._session.execute(stmt)

    async def _sync_genres(self, titles: Iterable[Title]) -> None:
        result = await self._session.execute(
            select(TitlesTable.imdb_id, TitlesTable.id).where(
                TitlesTable.imdb_id.in_([m.imdb_id.value for m in titles])
            )
        )
        title_id_by_imdb: dict[str, UUID] = dict(result.all())

        desired: dict[UUID, set[UUID]] = {
            title_id_by_imdb[m.imdb_id.value]: {UUID(g.value) for g in m.genre_ids}
            for m in titles
        }
        current = await self._get_genre_ids_by_title(list(desired))

        to_add: list[dict] = []
        to_remove: list[tuple[UUID, UUID]] = []
        for title_id, genre_ids in desired.items():
            existing = set(current.get(title_id, []))
            to_add.extend(
                {"title_id": title_id, "genre_id": g} for g in genre_ids - existing
            )
            to_remove.extend((title_id, g) for g in existing - genre_ids)

        if to_remove:
            await self._session.execute(
                delete(TitleGenresTable).where(
                    tuple_(TitleGenresTable.title_id, TitleGenresTable.genre_id).in_(
                        to_remove
                    )
                )
            )
        if to_add:
            await self._session.execute(
                insert(TitleGenresTable).values(to_add).on_conflict_do_nothing()
            )

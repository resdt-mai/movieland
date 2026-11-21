from collections import defaultdict
from collections.abc import Iterable
from itertools import islice
from typing import Iterable, Iterator, TypeVar
from uuid import UUID

from sqlalchemy import delete, or_, select, tuple_
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from movie.domain.entities import Movie
from movie.domain.repository import IMovieRepository
from shared.domain.value_objects import IMDBId
from shared.infrastructure.persistence.tables import MovieGenresTable, MoviesTable

from .mappers import MovieMapper

# 7 params per row: 1000 * 7 << asyncpg limits (32 767)
_BATCH_SIZE = 1000

T = TypeVar("T")


def _batched(items: Iterable[T], size: int) -> Iterator[list[T]]:
    it = iter(items)
    while batch := list(islice(it, size)):
        yield batch


class SqlAlchemyMovieRepository(IMovieRepository):

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_many_by_imdb_ids(self, ids: Iterable[IMDBId]) -> list[Movie]:
        unique_ids = {id.value for id in ids}

        if not unique_ids:
            return []

        movies: list[Movie] = []
        for batch in _batched(unique_ids, _BATCH_SIZE):
            stmt = select(MoviesTable).where(MoviesTable.imdb_id.in_(batch))
            rows = (await self._session.scalars(stmt)).all()

            genre_ids_by_movie = await self._get_genre_ids_by_movie(
                [row.id for row in rows]
            )
            movies.extend(
                MovieMapper.to_domain(row, genre_ids_by_movie.get(row.id, []))
                for row in rows
            )

        return movies

    async def _get_genre_ids_by_movie(
        self,
        movie_ids: Iterable[UUID],
    ) -> dict[UUID, list[UUID]]:
        if not movie_ids:
            return {}

        stmt = (
            select(MovieGenresTable.movie_id, MovieGenresTable.genre_id)
            .where(MovieGenresTable.movie_id.in_(movie_ids))
            .order_by(MovieGenresTable.movie_id, MovieGenresTable.genre_id)
        )
        result = await self._session.execute(stmt)

        grouped: dict[UUID, list[UUID]] = defaultdict(list)
        for movie_id, genre_id in result:
            grouped[movie_id].append(genre_id)

        return grouped

    async def save_many(self, movies: Iterable[Movie]) -> None:
        unique = {movie.imdb_id: movie for movie in movies}

        for batch in _batched(unique.values(), _BATCH_SIZE):
            await self._upsert_movies(batch)
            await self._sync_genres(batch)

    async def _upsert_movies(self, movies: Iterable[Movie]) -> None:
        rows = [MovieMapper.to_row(movie) for movie in movies]
        stmt = insert(MoviesTable).values(rows)
        excluded = stmt.excluded
        stmt = stmt.on_conflict_do_update(
            index_elements=[MoviesTable.imdb_id],
            set_={
                "title": excluded.title,
                "original_title": excluded.original_title,
                "overview": excluded.overview,
                "poster_path": excluded.poster_path,
                "backdrop_path": excluded.backdrop_path,
                "is_adult": excluded.is_adult,
                "budget": excluded.budget,
                "revenue": excluded.revenue,
                "popularity": excluded.popularity,
                "vote_average": excluded.vote_average,
                "vote_count": excluded.vote_count,
                "release_date": excluded.release_date,
                "runtime": excluded.runtime,
                "fetched_at": excluded.fetched_at,
            },
            where=or_(
                MoviesTable.title.is_distinct_from(excluded.title),
                MoviesTable.original_title.is_distinct_from(excluded.original_title),
                MoviesTable.overview.is_distinct_from(excluded.overview),
                MoviesTable.poster_path.is_distinct_from(excluded.poster_path),
                MoviesTable.backdrop_path.is_distinct_from(excluded.backdrop_path),
                MoviesTable.is_adult.is_distinct_from(excluded.is_adult),
                MoviesTable.budget.is_distinct_from(excluded.budget),
                MoviesTable.revenue.is_distinct_from(excluded.revenue),
                MoviesTable.popularity.is_distinct_from(excluded.popularity),
                MoviesTable.vote_average.is_distinct_from(excluded.vote_average),
                MoviesTable.vote_count.is_distinct_from(excluded.vote_count),
                MoviesTable.release_date.is_distinct_from(excluded.release_date),
                MoviesTable.runtime.is_distinct_from(excluded.runtime),
                MoviesTable.fetched_at.is_distinct_from(excluded.fetched_at),
            ),
        )

        await self._session.execute(stmt)

    async def _sync_genres(self, movies: Iterable[Movie]) -> None:
        result = await self._session.execute(
            select(MoviesTable.imdb_id, MoviesTable.id).where(
                MoviesTable.imdb_id.in_([m.imdb_id.value for m in movies])
            )
        )
        movie_id_by_imdb: dict[str, UUID] = dict(result.all())

        desired: dict[UUID, set[UUID]] = {
            movie_id_by_imdb[m.imdb_id.value]: {UUID(g.value) for g in m.genre_ids}
            for m in movies
        }
        current = await self._get_genre_ids_by_movie(list(desired))

        to_add: list[dict] = []
        to_remove: list[tuple[UUID, UUID]] = []
        for movie_id, genre_ids in desired.items():
            existing = set(current.get(movie_id, []))
            to_add.extend(
                {"movie_id": movie_id, "genre_id": g} for g in genre_ids - existing
            )
            to_remove.extend((movie_id, g) for g in existing - genre_ids)

        if to_remove:
            await self._session.execute(
                delete(MovieGenresTable).where(
                    tuple_(MovieGenresTable.movie_id, MovieGenresTable.genre_id).in_(
                        to_remove
                    )
                )
            )
        if to_add:
            await self._session.execute(
                insert(MovieGenresTable).values(to_add).on_conflict_do_nothing()
            )

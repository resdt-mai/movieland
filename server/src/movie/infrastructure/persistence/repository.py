from collections.abc import Iterable
from itertools import islice
from typing import Iterable, Iterator, TypeVar

from sqlalchemy import or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from movie.domain.entities import Movie
from movie.domain.repository import IMovieRepository
from shared.domain.value_objects import IMDBId
from shared.infrastructure.persistence.tables import MoviesTable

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
            result = await self._session.scalars(stmt)
            movies.extend(MovieMapper.to_domain(row) for row in result)

        return movies

    async def save_many(self, movies: Iterable[Movie]) -> None:
        for batch in _batched(
            (MovieMapper.to_row(movie) for movie in movies),
            _BATCH_SIZE,
        ):
            stmt = insert(MoviesTable).values(batch)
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
                    MoviesTable.original_title.is_distinct_from(
                        excluded.original_title
                    ),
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

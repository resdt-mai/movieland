from typing import Iterable, Protocol

from shared.domain.value_objects import IMDBId

from .entities import Movie


class IMovieRepository(Protocol):

    async def get_many_by_imdb_ids(self, ids: Iterable[IMDBId]) -> list[Movie]: ...
    async def save_many(self, movies: Iterable[Movie]) -> None: ...

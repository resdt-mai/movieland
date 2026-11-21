from typing import Iterable, Protocol

from .entities import Genre


class IGenreRepository(Protocol):

    async def get_all(self) -> list[Genre]: ...
    async def save_many(self, genres: Iterable[Genre]) -> None: ...

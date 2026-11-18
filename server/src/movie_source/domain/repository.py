from typing import Iterable, Protocol

from .entities import MovieSource


class IMovieSourceRepository(Protocol):

    async def get_by_provider(self) -> list[MovieSource]: ...
    async def get_active_orphans(self) -> list[MovieSource]: ...
    async def save_many(self, sources: Iterable[MovieSource]) -> None: ...

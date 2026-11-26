from typing import Iterable, Protocol

from shared.domain.value_objects import IMDBId

from .entities import Title
from .value_objects import TitleType


class ITitleRepository(Protocol):

    async def get_many_by_tmdb_ids(
        self, keys: Iterable[tuple[TitleType, int]]
    ) -> list[Title]: ...
    async def get_many_by_imdb_ids(self, ids: Iterable[IMDBId]) -> list[Title]: ...
    async def save_many(self, titles: Iterable[Title]) -> None: ...

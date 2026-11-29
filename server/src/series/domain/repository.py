from typing import Iterable, Protocol

from .entities import Season
from .value_objects import SeasonKey


class ISeasonRepository(Protocol):

    async def get_by_keys(self, keys: Iterable[SeasonKey]) -> list[Season]: ...
    async def save_many(self, seasons: Iterable[Season]) -> None: ...

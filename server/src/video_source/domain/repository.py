from typing import Iterable, Protocol

from .entities import VideoSource


class IVideoSourceRepository(Protocol):

    async def get_by_provider(self) -> list[VideoSource]: ...
    async def get_active_orphans(self) -> list[VideoSource]: ...
    async def save_many(self, sources: Iterable[VideoSource]) -> None: ...

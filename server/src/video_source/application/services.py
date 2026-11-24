from typing import Protocol

from .dto import ExternalVideoSourceDto


class IVideoSourceProvider(Protocol):

    async def fetch(self) -> list[ExternalVideoSourceDto]: ...

from typing import Iterable, Protocol

from shared.domain.value_objects import IMDBId

from .dto import FetchResultDto


class ITitleService(Protocol):

    async def fetch_titles(
        self, imdb_ids: Iterable[IMDBId]
    ) -> list[FetchResultDto]: ...

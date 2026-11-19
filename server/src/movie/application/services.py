from typing import Iterable, Protocol

from shared.domain.value_objects import IMDBId

from .dto import FetchResultDto


class ITMDBService(Protocol):

    async def fetch_movies(
        self, imdb_ids: Iterable[IMDBId]
    ) -> list[FetchResultDto]: ...

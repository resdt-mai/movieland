from typing import Protocol

from .dto import ProviderMovieData


class IProviderService(Protocol):

    async def get_movies(self) -> list[ProviderMovieData]: ...

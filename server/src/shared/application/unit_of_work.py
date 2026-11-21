from abc import ABC, abstractmethod
from types import TracebackType
from typing import Optional, Self

from genre.domain.repository import IGenreRepository
from movie.domain.repository import IMovieRepository
from movie_source.domain.repository import IMovieSourceRepository


class AsyncUnitOfWork(ABC):

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: Optional[type[BaseException]],
        exc: Optional[BaseException],
        tb: Optional[TracebackType],
    ) -> None:
        if exc_type:
            await self.rollback()

    async def commit(self) -> None:
        await self._commit()

    @abstractmethod
    async def _commit(self) -> None: ...

    @abstractmethod
    async def rollback(self) -> None: ...


class MovieUnitOfWork(AsyncUnitOfWork):
    movie: IMovieRepository
    movie_source: IMovieSourceRepository
    genre: IGenreRepository

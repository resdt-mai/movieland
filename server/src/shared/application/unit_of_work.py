from abc import ABC, abstractmethod
from types import TracebackType
from typing import Optional, Self

from genre.domain.repository import IGenreRepository
from series.application.services import ISeasonCandidateService
from series.domain.repository import ISeasonRepository
from title.domain.repository import ITitleRepository
from video_source.domain.repository import IVideoSourceRepository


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


class CinemaUnitOfWork(AsyncUnitOfWork):
    title: ITitleRepository
    season: ISeasonRepository
    season_candidates: ISeasonCandidateService
    video_source: IVideoSourceRepository
    genre: IGenreRepository

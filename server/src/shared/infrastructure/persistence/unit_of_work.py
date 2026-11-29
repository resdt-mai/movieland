from abc import abstractmethod
from types import TracebackType
from typing import Optional, Self

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from genre.infrastructure.persistence.repository import SqlAlchemyGenreRepository
from series.infrastructure.persistence.repository import SqlAlchemySeasonRepository
from series.infrastructure.services import SqlAlchemySeasonCandidateService
from shared.application.unit_of_work import AsyncUnitOfWork, CinemaUnitOfWork
from title.infrastructure.persistence.repository import SqlAlchemyTitleRepository
from video_source.infrastructure.persistence.repository import (
    SqlAlchemyVideoSourceRepository,
)


class SqlAlchemyAsyncUnitOfWork(AsyncUnitOfWork):

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory
        self._session: Optional[AsyncSession] = None

    @property
    def session(self) -> AsyncSession:
        if self._session is None:
            raise RuntimeError("UnitOfWork is not active: use 'async with'")
        return self._session

    async def __aenter__(self) -> Self:
        if self._session is not None:
            raise RuntimeError("UnitOfWork is already active")
        self._session = self._session_factory()
        self._init_repositories(self._session)
        return await super().__aenter__()

    async def __aexit__(
        self,
        exc_type: Optional[type[BaseException]],
        exc: Optional[BaseException],
        tb: Optional[TracebackType],
    ) -> None:
        try:
            await super().__aexit__(exc_type, exc, tb)
        finally:
            await self.session.close()
            self._session = None

    async def _commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()

    @abstractmethod
    def _init_repositories(self, session: AsyncSession) -> None: ...


class SqlAlchemyCinemaUnitOfWork(SqlAlchemyAsyncUnitOfWork, CinemaUnitOfWork):

    def _init_repositories(self, session: AsyncSession) -> None:
        self.title = SqlAlchemyTitleRepository(session)
        self.season = SqlAlchemySeasonRepository(session)
        self.season_candidates = SqlAlchemySeasonCandidateService(session)
        self.genre = SqlAlchemyGenreRepository(session)
        self.video_source = SqlAlchemyVideoSourceRepository(session)

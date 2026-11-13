from sqlalchemy.ext.asyncio import AsyncSession

from movie_source.application.ports import MovieSourceUnitOfWork
from shared.infrastructure.persistence.unit_of_work import SqlAlchemyAsyncUnitOfWork

from .repository import SqlAlchemyMovieSourceRepository


class SqlAlchemyMovieSourceUnitOfWork(SqlAlchemyAsyncUnitOfWork, MovieSourceUnitOfWork):

    def _init_repositories(self, session: AsyncSession) -> None:
        self.movie_source = SqlAlchemyMovieSourceRepository(session)

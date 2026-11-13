from movie_source.domain.repository import IMovieSourceRepository
from shared.application.unit_of_work import AsyncUnitOfWork


class MovieSourceUnitOfWork(AsyncUnitOfWork):
    movie_source: IMovieSourceRepository

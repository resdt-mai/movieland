from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from functools import partial

from httpx import AsyncClient, Limits, Timeout
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from genre.application.query_handlers import ActiveGenresHandler
from movie.application.command_handlers import FetchMoviesHandler
from movie.application.query_handlers import (
    HeroesHandler,
    MovieCardsHandler,
    MovieHandler,
    SearchHandler,
    TopNHandler,
)
from movie.infrastructure.services import HTTPTMDBService
from movie_source.application.command_handlers import UpdateSourcesHandler
from movie_source.infrastructure.services import HTTPKodikProviderService
from settings import Settings
from shared.infrastructure.persistence.unit_of_work import SqlAlchemyMovieUnitOfWork


@dataclass(frozen=True, slots=True)
class AppContainer:
    update_sources: UpdateSourcesHandler
    fetch_movies: FetchMoviesHandler

    get_heroes: HeroesHandler
    get_top_n: TopNHandler
    get_movie_cards: MovieCardsHandler
    get_movie: MovieHandler
    search_movies: SearchHandler

    get_genres: ActiveGenresHandler


@asynccontextmanager
async def bootstrap(settings: Settings) -> AsyncGenerator[AppContainer]:
    engine = create_async_engine(
        settings.database_url,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_pre_ping=True,
    )
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    provider_http_client = AsyncClient(
        base_url=settings.provider_base_url,
        timeout=Timeout(
            connect=settings.provider_connect_timeout,
            read=settings.provider_read_timeout,
            write=10.0,
            pool=5.0,
        ),
        limits=Limits(max_connections=5, max_keepalive_connections=2),
    )
    tmdb_http_client = AsyncClient(
        base_url=settings.tmdb_base_url,
        headers={
            "Authorization": f"Bearer {settings.tmdb_api_token}",
            "Accept": "application/json",
        },
        timeout=Timeout(15.0, connect=5.0),
        http2=True,
    )

    try:
        provider = HTTPKodikProviderService(
            provider_http_client,
            api_key=settings.provider_api_key,
            page_size=settings.provider_page_size,
            max_attempts=settings.provider_max_attempts,
        )
        tmdb = HTTPTMDBService(tmdb_http_client)
        uow_factory = partial(SqlAlchemyMovieUnitOfWork, session_factory)
        yield AppContainer(
            update_sources=UpdateSourcesHandler(
                uow_factory=uow_factory,
                provider=provider,
                degradation_coefficient=settings.provider_degradation_coefficient,
            ),
            fetch_movies=FetchMoviesHandler(
                uow_factory=uow_factory,
                tmdb_service=tmdb,
                retry_after=settings.provider_retry_period,
            ),
            get_heroes=HeroesHandler(session_factory),
            get_top_n=TopNHandler(session_factory),
            get_movie_cards=MovieCardsHandler(session_factory),
            get_movie=MovieHandler(session_factory),
            search_movies=SearchHandler(session_factory),
            get_genres=ActiveGenresHandler(session_factory),
        )
    finally:
        await engine.dispose()

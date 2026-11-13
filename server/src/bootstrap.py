from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from dataclasses import dataclass
from functools import partial

import httpx
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from movie_source.application.command_handlers import UpdateSourcesHandler
from movie_source.infrastructure.persistence.unit_of_work import (
    SqlAlchemyMovieSourceUnitOfWork,
)
from movie_source.infrastructure.provider import HttpProviderService
from settings import Settings


@dataclass(frozen=True, slots=True)
class AppContainer:
    update_sources: UpdateSourcesHandler


@asynccontextmanager
async def bootstrap(settings: Settings) -> AsyncGenerator[AppContainer]:
    engine = create_async_engine(
        settings.database_url,
        pool_size=settings.db_pool_size,
        max_overflow=settings.db_max_overflow,
        pool_pre_ping=True,
    )
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    http_client = httpx.AsyncClient(
        base_url=settings.provider_base_url,
        timeout=httpx.Timeout(
            connect=settings.provider_connect_timeout,
            read=settings.provider_read_timeout,
            write=10.0,
            pool=5.0,
        ),
        limits=httpx.Limits(max_connections=5, max_keepalive_connections=2),
    )

    try:
        provider = HttpProviderService(
            http_client,
            api_key=settings.provider_api_key,
            page_size=settings.provider_page_size,
            max_attempts=settings.provider_max_attempts,
        )

        movie_source_uow_factory = partial(
            SqlAlchemyMovieSourceUnitOfWork,
            session_factory,
        )

        yield AppContainer(
            update_sources=UpdateSourcesHandler(
                uow_factory=movie_source_uow_factory,
                provider=provider,
            ),
        )
    finally:
        await engine.dispose()

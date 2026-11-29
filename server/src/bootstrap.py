from collections.abc import AsyncGenerator
from contextlib import AsyncExitStack, asynccontextmanager
from dataclasses import dataclass
from functools import partial
from typing import Callable

from httpx import AsyncClient, Limits, Timeout
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from genre.application.query_handlers import ActiveGenresHandler
from series.application.command_handlers import FetchSeasonsHandler
from series.application.query_handlers import (
    EpisodeHandler,
    SeasonEpisodesHandler,
    SeriesHandler,
)
from settings import Settings
from shared.infrastructure.persistence.unit_of_work import SqlAlchemyCinemaUnitOfWork
from shared.infrastructure.services import HTTPTMDBService
from title.application.command_handlers import FetchTitlesHandler
from title.application.query_handlers import (
    HeroesHandler,
    MovieHandler,
    SearchHandler,
    TitleCardsHandler,
    TopNHandler,
)
from video_source.application.command_handlers import UpdateVideoSourcesHandler
from video_source.infrastructure.services import HTTPKodikProvider


@dataclass(frozen=True, slots=True)
class Infrastructure:
    session_factory: async_sessionmaker[AsyncSession]
    uow_factory: Callable[[], SqlAlchemyCinemaUnitOfWork]
    provider: HTTPKodikProvider
    title_service: HTTPTMDBService
    season_service: HTTPTMDBService


@dataclass(frozen=True, slots=True)
class CommandContainer:
    update_sources: UpdateVideoSourcesHandler
    fetch_titles: FetchTitlesHandler
    fetch_seasons: FetchSeasonsHandler


@dataclass(frozen=True, slots=True)
class QueryContainer:
    get_heroes: HeroesHandler
    get_top_n: TopNHandler
    get_title_cards: TitleCardsHandler
    get_movie: MovieHandler
    get_series: SeriesHandler
    get_season: SeasonEpisodesHandler
    get_episode: EpisodeHandler
    search_titles: SearchHandler
    get_genres: ActiveGenresHandler


@dataclass(frozen=True, slots=True)
class AppContainer:
    commands: CommandContainer
    queries: QueryContainer


@asynccontextmanager
async def _open_infrastructure(settings: Settings) -> AsyncGenerator[Infrastructure]:
    async with AsyncExitStack() as stack:
        engine = create_async_engine(
            settings.database_url,
            pool_size=settings.db_pool_size,
            max_overflow=settings.db_max_overflow,
            pool_pre_ping=True,
        )

        stack.push_async_callback(engine.dispose)
        session_factory = async_sessionmaker(engine, expire_on_commit=False)

        provider_http_client = await stack.enter_async_context(
            AsyncClient(
                base_url=settings.provider_base_url,
                timeout=Timeout(
                    connect=settings.provider_connect_timeout,
                    read=settings.provider_read_timeout,
                    write=10.0,
                    pool=5.0,
                ),
                limits=Limits(max_connections=5, max_keepalive_connections=2),
            )
        )
        tmdb_http_client = await stack.enter_async_context(
            AsyncClient(
                base_url=settings.tmdb_base_url,
                headers={
                    "Authorization": f"Bearer {settings.tmdb_api_token}",
                    "Accept": "application/json",
                },
                timeout=Timeout(15.0, connect=5.0),
                http2=True,
            )
        )

        yield Infrastructure(
            session_factory=session_factory,
            uow_factory=partial(SqlAlchemyCinemaUnitOfWork, session_factory),
            provider=HTTPKodikProvider(
                provider_http_client,
                api_key=settings.provider_api_key,
                page_size=settings.provider_page_size,
                max_attempts=settings.provider_max_attempts,
            ),
            title_service=HTTPTMDBService(tmdb_http_client),
            season_service=HTTPTMDBService(tmdb_http_client),
        )


def _build_commands(infra: Infrastructure, settings: Settings) -> CommandContainer:
    return CommandContainer(
        update_sources=UpdateVideoSourcesHandler(
            uow_factory=infra.uow_factory,
            provider=infra.provider,
            degradation_coefficient=settings.provider_degradation_coefficient,
        ),
        fetch_titles=FetchTitlesHandler(
            uow_factory=infra.uow_factory,
            title_service=infra.title_service,
            retry_after=settings.tmdb_retry_period,
        ),
        fetch_seasons=FetchSeasonsHandler(
            uow_factory=infra.uow_factory,
            season_service=infra.season_service,
            running_cooldown=settings.series_running_cooldown,
            completed_cooldown=settings.series_completed_cooldown,
        ),
    )


def _build_queries(infra: Infrastructure) -> QueryContainer:
    session_factory = infra.session_factory
    return QueryContainer(
        get_heroes=HeroesHandler(session_factory),
        get_top_n=TopNHandler(session_factory),
        get_title_cards=TitleCardsHandler(session_factory),
        get_movie=MovieHandler(session_factory),
        get_series=SeriesHandler(session_factory),
        get_season=SeasonEpisodesHandler(session_factory),
        get_episode=EpisodeHandler(session_factory),
        search_titles=SearchHandler(session_factory),
        get_genres=ActiveGenresHandler(session_factory),
    )


@asynccontextmanager
async def bootstrap(settings: Settings) -> AsyncGenerator[AppContainer]:
    async with _open_infrastructure(settings) as infra:
        yield AppContainer(
            commands=_build_commands(infra, settings),
            queries=_build_queries(infra),
        )


@asynccontextmanager
async def bootstrap_commands(settings: Settings) -> AsyncGenerator[CommandContainer]:
    async with _open_infrastructure(settings) as infra:
        yield _build_commands(infra, settings)

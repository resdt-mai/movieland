from fastapi import APIRouter, Depends

from bootstrap import AppContainer
from series.application.commands import FetchSeasonsCommand
from series.application.queries import EpisodeQuery, SeasonEpisodesQuery, SeriesQuery
from shared.api.dependencies import get_container
from shared.domain.value_objects import TitleId

series = APIRouter(prefix="/series")


@series.post("/fetch")
async def fetch(container: AppContainer = Depends(get_container)):
    command = FetchSeasonsCommand()
    await container.commands.fetch_seasons.execute(command)


@series.get("/{title_id}")
async def get_series(title_id: str, container: AppContainer = Depends(get_container)):
    query = SeriesQuery(title_id=TitleId(title_id))
    series = await container.queries.get_series.execute(query)
    return {"series": series.to_record() if series else None}


@series.get("/{title_id}/seasons/{season_number}/episodes")
async def get_season_episodes(
    title_id: str,
    season_number: int,
    container: AppContainer = Depends(get_container),
):
    query = SeasonEpisodesQuery(
        title_id=TitleId(title_id),
        season_number=season_number,
    )
    episodes = await container.queries.get_season.execute(query)
    return {"episodes": [e.to_record() for e in episodes]}


@series.get("/{title_id}/seasons/{season_number}/episodes/{episode_number}")
async def get_episode(
    title_id: str,
    season_number: int,
    episode_number: int,
    container: AppContainer = Depends(get_container),
):
    query = EpisodeQuery(
        title_id=TitleId(title_id),
        season_number=season_number,
        episode_number=episode_number,
    )
    episode = await container.queries.get_episode.execute(query)
    return {"episode": episode.to_record() if episode else None}

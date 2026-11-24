from fastapi import APIRouter, Depends

from bootstrap import AppContainer
from shared.api.dependencies import get_container
from video_source.application.commands import UpdateVideoSourcesCommand

sources = APIRouter(prefix="/movie_sources")


@sources.post("/update")
async def update(container: AppContainer = Depends(get_container)):
    command = UpdateVideoSourcesCommand()
    await container.commands.update_sources.execute(command)

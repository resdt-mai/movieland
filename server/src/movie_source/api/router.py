from fastapi import APIRouter, Depends

from bootstrap import AppContainer
from movie_source.application.commands import UpdateSourcesCommand
from shared.api.dependencies import get_container

router = APIRouter(prefix="/movie_sources")


@router.post("/update")
async def update(container: AppContainer = Depends(get_container)):
    command = UpdateSourcesCommand(degradation_coefficient=0.3)
    await container.update_sources.execute(command)

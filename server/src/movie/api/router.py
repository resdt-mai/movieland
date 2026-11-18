from fastapi import APIRouter, Depends

from bootstrap import AppContainer
from movie.application.commands import FetchMoviesCommand

from .dependencies import get_container

router = APIRouter(prefix="/movies")


@router.post("/fetch")
async def fetch(container: AppContainer = Depends(get_container)):
    command = FetchMoviesCommand()
    await container.fetch_movies.execute(command)

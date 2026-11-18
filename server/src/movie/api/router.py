from fastapi import APIRouter, Depends

from bootstrap import AppContainer
from movie.application.commands import FetchMoviesCommand
from movie.application.queries import MovieCardsQuery, MovieQuery
from shared.domain.value_objects import MovieId

from .dependencies import get_container

router = APIRouter(prefix="/movies")


@router.get("/")
async def get_movie_cards(
    page: int,
    page_size: int,
    container: AppContainer = Depends(get_container),
):
    query = MovieCardsQuery(page=page, page_size=page_size)
    cards = await container.get_movie_cards.execute(query)
    return {"cards": [c.to_record() for c in cards.items], "total": cards.total}


@router.post("/fetch")
async def fetch(container: AppContainer = Depends(get_container)):
    command = FetchMoviesCommand()
    await container.fetch_movies.execute(command)


@router.get("/{movie_id}")
async def get_movie(movie_id: str, container: AppContainer = Depends(get_container)):
    query = MovieQuery(movie_id=MovieId(movie_id))
    movie = await container.get_movie.execute(query)
    return {"movie": movie.to_record() if movie else None}

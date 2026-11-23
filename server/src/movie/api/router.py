from typing import Optional

from fastapi import APIRouter, Depends

from bootstrap import AppContainer
from movie.application.commands import FetchMoviesCommand
from movie.application.queries import (
    HeroQuery,
    MovieCardsQuery,
    MovieQuery,
    SearchQuery,
    TopNQuery,
)
from shared.api.dependencies import get_container
from shared.domain.value_objects import GenreId, MovieId

router = APIRouter(prefix="/movies")


@router.get("/")
async def get_movie_cards(
    page: int,
    page_size: int,
    genre_id: Optional[str] = None,
    container: AppContainer = Depends(get_container),
):
    parsed_genre_id = GenreId(genre_id) if genre_id else None
    query = MovieCardsQuery(page=page, page_size=page_size, genre_id=parsed_genre_id)
    cards = await container.queries.get_movie_cards.execute(query)
    return {"cards": [c.to_record() for c in cards.items], "total": cards.total}


@router.get("/search")
async def search_movies(
    request: str,
    response_size: int,
    container: AppContainer = Depends(get_container),
):
    query = SearchQuery(request=request, response_size=response_size)
    cards = await container.queries.search_movies.execute(query)
    return {"cards": [c.to_record() for c in cards]}


@router.get("/hero_slides")
async def get_heroes(count: int, container: AppContainer = Depends(get_container)):
    query = HeroQuery(count)
    slides = await container.queries.get_heroes.execute(query)
    return {"slides": [s.to_record() for s in slides]}


@router.get("/top")
async def get_top_n(n: int, container: AppContainer = Depends(get_container)):
    query = TopNQuery(n)
    cards = await container.queries.get_top_n.execute(query)
    return {"cards": [c.to_record() for c in cards]}


@router.post("/fetch")
async def fetch(container: AppContainer = Depends(get_container)):
    command = FetchMoviesCommand()
    await container.commands.fetch_movies.execute(command)


@router.get("/{movie_id}")
async def get_movie(movie_id: str, container: AppContainer = Depends(get_container)):
    query = MovieQuery(movie_id=MovieId(movie_id))
    movie = await container.queries.get_movie.execute(query)
    return {"movie": movie.to_record() if movie else None}

from typing import Optional

from fastapi import APIRouter, Depends

from bootstrap import AppContainer
from shared.api.dependencies import get_container
from shared.domain.value_objects import GenreId, TitleId
from title.application.commands import FetchTitlesCommand
from title.application.queries import (
    HeroQuery,
    MovieQuery,
    SearchQuery,
    TitleCardsQuery,
    TopNQuery,
)
from title.domain.value_objects import TitleType

titles = APIRouter(prefix="/titles")
movies = APIRouter(prefix="/movies")


@titles.get("/")
async def get_title_cards(
    page: int,
    page_size: int,
    genre_id: Optional[str] = None,
    title_type: Optional[TitleType] = None,
    container: AppContainer = Depends(get_container),
):
    parsed_genre_id = GenreId(genre_id) if genre_id else None
    query = TitleCardsQuery(
        page=page,
        page_size=page_size,
        genre_id=parsed_genre_id,
        title_type=title_type,
    )
    cards = await container.queries.get_title_cards.execute(query)
    return {"cards": [c.to_record() for c in cards.items], "total": cards.total}


@titles.get("/search")
async def search_titles(
    request: str,
    response_size: int,
    title_type: Optional[TitleType] = None,
    container: AppContainer = Depends(get_container),
):
    query = SearchQuery(
        request=request, response_size=response_size, title_type=title_type
    )
    cards = await container.queries.search_titles.execute(query)
    return {"cards": [c.to_record() for c in cards]}


@titles.get("/hero_slides")
async def get_heroes(
    count: int,
    title_type: Optional[TitleType] = None,
    container: AppContainer = Depends(get_container),
):
    query = HeroQuery(count=count, title_type=title_type)
    slides = await container.queries.get_heroes.execute(query)
    return {"slides": [s.to_record() for s in slides]}


@titles.get("/top")
async def get_top_n(
    n: int,
    title_type: Optional[TitleType] = None,
    container: AppContainer = Depends(get_container),
):
    query = TopNQuery(n=n, title_type=title_type)
    cards = await container.queries.get_top_n.execute(query)
    return {"cards": [c.to_record() for c in cards]}


@titles.post("/fetch")
async def fetch(container: AppContainer = Depends(get_container)):
    command = FetchTitlesCommand()
    await container.commands.fetch_titles.execute(command)


@movies.get("/{title_id}")
async def get_movie(title_id: str, container: AppContainer = Depends(get_container)):
    query = MovieQuery(movie_id=TitleId(title_id))
    movie = await container.queries.get_movie.execute(query)
    return {"movie": movie.to_record() if movie else None}

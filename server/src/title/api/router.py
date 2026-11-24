from typing import Optional

from fastapi import APIRouter, Depends

from bootstrap import AppContainer
from shared.api.dependencies import get_container
from shared.domain.value_objects import GenreId, TitleId
from title.application.commands import FetchTitlesCommand
from title.application.queries import (
    HeroQuery,
    SearchQuery,
    TitleCardsQuery,
    TitleQuery,
    TopNQuery,
)

titles = APIRouter(prefix="/movies")


@titles.get("/")
async def get_title_cards(
    page: int,
    page_size: int,
    genre_id: Optional[str] = None,
    container: AppContainer = Depends(get_container),
):
    parsed_genre_id = GenreId(genre_id) if genre_id else None
    query = TitleCardsQuery(page=page, page_size=page_size, genre_id=parsed_genre_id)
    cards = await container.queries.get_title_cards.execute(query)
    return {"cards": [c.to_record() for c in cards.items], "total": cards.total}


@titles.get("/search")
async def search_titles(
    request: str,
    response_size: int,
    container: AppContainer = Depends(get_container),
):
    query = SearchQuery(request=request, response_size=response_size)
    cards = await container.queries.search_titles.execute(query)
    return {"cards": [c.to_record() for c in cards]}


@titles.get("/hero_slides")
async def get_heroes(count: int, container: AppContainer = Depends(get_container)):
    query = HeroQuery(count)
    slides = await container.queries.get_heroes.execute(query)
    return {"slides": [s.to_record() for s in slides]}


@titles.get("/top")
async def get_top_n(n: int, container: AppContainer = Depends(get_container)):
    query = TopNQuery(n)
    cards = await container.queries.get_top_n.execute(query)
    return {"cards": [c.to_record() for c in cards]}


@titles.post("/fetch")
async def fetch(container: AppContainer = Depends(get_container)):
    command = FetchTitlesCommand()
    await container.commands.fetch_titles.execute(command)


@titles.get("/{title_id}")
async def get_title(title_id: str, container: AppContainer = Depends(get_container)):
    query = TitleQuery(title_id=TitleId(title_id))
    title = await container.queries.get_title.execute(query)
    return {"movie": title.to_record() if title else None}

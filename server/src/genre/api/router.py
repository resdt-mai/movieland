from fastapi import APIRouter, Depends

from bootstrap import AppContainer
from genre.application.queries import ActiveGenresQuery
from shared.api.dependencies import get_container

router = APIRouter(prefix="/genres")


@router.get("/")
async def get_movie_genres(container: AppContainer = Depends(get_container)):
    query = ActiveGenresQuery()
    genres = await container.queries.get_genres.execute(query)
    return {"genres": [g.to_record() for g in genres]}

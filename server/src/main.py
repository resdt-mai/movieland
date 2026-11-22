from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from bootstrap import bootstrap
from genre.api.router import router as genre_router
from logger import setup_logging
from movie.api.router import router as movie_router
from movie_source.api.router import router as movie_sources_router
from settings import Settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    settings = Settings()

    setup_logging(settings.log_level)

    async with bootstrap(settings) as container:
        app.state.container = container
        yield


app = FastAPI(lifespan=lifespan)
app.include_router(movie_sources_router)
app.include_router(movie_router)
app.include_router(genre_router)


@app.get("/")
async def root():
    return {"message": "The server is running. Welcome!"}

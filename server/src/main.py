from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from bootstrap import bootstrap
from genre.api.router import genres
from logger import setup_logging
from series.api.router import series
from settings import Settings
from title.api.router import movies, titles
from video_source.api.router import sources


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    settings = Settings()

    setup_logging(settings.log_level)

    async with bootstrap(settings) as container:
        app.state.container = container
        yield


app = FastAPI(lifespan=lifespan)
app.include_router(sources)
app.include_router(titles)
app.include_router(genres)
app.include_router(movies)
app.include_router(series)


@app.get("/")
async def root():
    return {"message": "The server is running. Welcome!"}

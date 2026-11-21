from collections import defaultdict
from datetime import datetime, timedelta, timezone
from itertools import batched
from typing import Callable

from genre.domain.entities import Genre
from movie.domain.entities import Movie
from movie_source.domain.entities import MovieSource
from shared.application.unit_of_work import MovieUnitOfWork
from shared.domain.value_objects import GenreId, GenreSourceId, IMDBId

from .commands import FetchMoviesCommand
from .dto import FetchStatusDto, GenreSourceDto
from .errors import InvalidTMDBResponseFormatError
from .services import ITMDBService


class FetchMoviesHandler:

    def __init__(
        self,
        uow_factory: Callable[[], MovieUnitOfWork],
        tmdb_service: ITMDBService,
        retry_after: timedelta,
    ) -> None:
        self._uow_factory = uow_factory
        self._tmdb_service = tmdb_service
        self._retry_after = retry_after

    async def execute(self, command: FetchMoviesCommand) -> None:
        unresolved_sources = await self._map_sources()
        for group in batched(unresolved_sources.items(), 100):
            source_package = dict(group)
            await self._fetch_movies(source_package)

    async def _map_sources(self) -> dict[IMDBId, list[MovieSource]]:
        async with self._uow_factory() as uow:
            sources = await uow.movie_source.get_active_orphans()

            now = datetime.now(timezone.utc)
            candidates: dict[IMDBId, list[MovieSource]] = defaultdict(list)
            for source in sources:
                imdb_id = source.data.key.imdb_id
                if imdb_id is not None and source.needs_mapping(now, self._retry_after):
                    candidates[imdb_id].append(source)

            movies = await uow.movie.get_many_by_imdb_ids(candidates.keys())

            updated_sources: list[MovieSource] = []
            unresolved_sources: dict[IMDBId, list[MovieSource]] = defaultdict(list)

            movie_map = {m.imdb_id: m for m in movies}
            for imdb_id, group in candidates.items():
                movie = movie_map.get(imdb_id)
                if movie:
                    for source in group:
                        source.map_movie(movie_id=movie.id, attempted_at=now)
                        updated_sources.append(source)
                else:
                    unresolved_sources[imdb_id].extend(group)

            await uow.movie_source.save_many(updated_sources)
            await uow.commit()

        return unresolved_sources

    async def _fetch_movies(self, sources: dict[IMDBId, list[MovieSource]]) -> None:
        results = await self._tmdb_service.fetch_movies(sources.keys())

        now = datetime.now(timezone.utc)
        updated_sources: list[MovieSource] = []

        not_founds = [r for r in results if r.status == FetchStatusDto.NOT_FOUND]
        for result in not_founds:
            matched_sources = sources.get(result.imdb_id, [])
            for source in matched_sources:
                source.mark_unresolved(now)
                updated_sources.append(source)

        async with self._uow_factory() as uow:
            genres = await uow.genre.get_all()
            genre_map: dict[GenreSourceId, Genre] = {g.source_id: g for g in genres}

            new_movies: list[Movie] = []
            updated_genres: dict[GenreId, Genre] = {}

            successes = [r for r in results if r.status == FetchStatusDto.SUCCESS]
            for result in successes:
                if not result.movie:
                    raise InvalidTMDBResponseFormatError

                genre_ids: list[GenreId] = []
                for source in result.genres or []:
                    genre = self._get_genre(source=source, existing_map=genre_map)
                    genre_map[genre.source_id] = genre
                    updated_genres[genre.id] = genre
                    genre_ids.append(genre.id)

                movie = Movie.create(
                    imdb_id=result.imdb_id,
                    details=result.movie,
                    genre_ids=genre_ids,
                    fetched_at=now,
                )
                new_movies.append(movie)

                matched_sources = sources.get(result.imdb_id, [])
                for source in matched_sources:
                    source.map_movie(movie_id=movie.id, attempted_at=now)
                    updated_sources.append(source)

            await uow.genre.save_many(updated_genres.values())
            await uow.movie.save_many(new_movies)
            await uow.movie_source.save_many(updated_sources)
            await uow.commit()

    @staticmethod
    def _get_genre(
        source: GenreSourceDto,
        existing_map: dict[GenreSourceId, Genre],
    ) -> Genre:
        genre = existing_map.get(source.id)

        if not genre:
            genre = Genre.create(source_id=source.id, name=source.name)
        else:
            genre.update(new_name=source.name)

        return genre

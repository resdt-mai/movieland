from collections import defaultdict
from datetime import datetime, timedelta, timezone
from itertools import batched
from typing import Callable

from genre.domain.entities import Genre
from shared.application.unit_of_work import CinemaUnitOfWork
from shared.domain.value_objects import GenreId, GenreSourceId, IMDBId
from title.domain.entities import Title
from title.domain.value_objects import TitleType
from video_source.domain.entities import VideoSource

from .commands import FetchTitlesCommand
from .dto import FetchStatusDto, GenreSourceDto
from .errors import InvalidTMDBResponseFormatError
from .services import ITitleService


class FetchTitlesHandler:

    def __init__(
        self,
        uow_factory: Callable[[], CinemaUnitOfWork],
        title_service: ITitleService,
        retry_after: timedelta,
    ) -> None:
        self._uow_factory = uow_factory
        self._title_service = title_service
        self._retry_after = retry_after

    async def execute(self, command: FetchTitlesCommand) -> None:
        unresolved_sources = await self._map_sources()
        for group in batched(unresolved_sources.items(), 100):
            source_package = dict(group)
            await self._fetch_titles(source_package)

    async def _map_sources(self) -> dict[IMDBId, list[VideoSource]]:
        async with self._uow_factory() as uow:
            sources = await uow.video_source.get_active_orphans()

            now = datetime.now(timezone.utc)
            candidates: dict[IMDBId, list[VideoSource]] = defaultdict(list)
            for source in sources:
                imdb_id = source.data.imdb_id
                if imdb_id is not None and source.needs_mapping(now, self._retry_after):
                    candidates[imdb_id].append(source)

            titles = await uow.title.get_many_by_imdb_ids(candidates.keys())

            updated_sources: list[VideoSource] = []
            unresolved_sources: dict[IMDBId, list[VideoSource]] = defaultdict(list)

            title_map = {t.imdb_id: t for t in titles}
            for imdb_id, group in candidates.items():
                title = title_map.get(imdb_id)
                if title:
                    for source in group:
                        source.map_title(title_id=title.id, attempted_at=now)
                        updated_sources.append(source)
                else:
                    unresolved_sources[imdb_id].extend(group)

            await uow.video_source.save_many(updated_sources)
            await uow.commit()

        return unresolved_sources

    async def _fetch_titles(self, sources: dict[IMDBId, list[VideoSource]]) -> None:
        results = await self._title_service.fetch_titles(sources.keys())

        now = datetime.now(timezone.utc)
        updated_sources: list[VideoSource] = []

        not_founds = [r for r in results if r.status == FetchStatusDto.NOT_FOUND]
        for result in not_founds:
            matched_sources = sources.get(result.imdb_id, [])
            for source in matched_sources:
                source.mark_unresolved(now)
                updated_sources.append(source)

        async with self._uow_factory() as uow:
            genres = await uow.genre.get_all()
            genre_map: dict[GenreSourceId, Genre] = {g.source_id: g for g in genres}

            new_titles: list[Title] = []
            updated_genres: dict[GenreId, Genre] = {}

            successes = [r for r in results if r.status == FetchStatusDto.SUCCESS]
            for result in successes:
                if not result.title_details or result.tmdb_id is None:
                    raise InvalidTMDBResponseFormatError

            existing_titles = await uow.title.get_many_by_tmdb_ids(
                (r.title_details.title_type, r.tmdb_id) for r in successes
            )
            title_by_tmdb: dict[tuple[TitleType, int], Title] = {
                (t.details.title_type, t.tmdb_id): t for t in existing_titles
            }

            for result in successes:
                if not result.title_details or result.tmdb_id is None:
                    raise InvalidTMDBResponseFormatError

                key = (result.title_details.title_type, result.tmdb_id)
                title = title_by_tmdb.get(key)

                if title is None:
                    genre_ids: list[GenreId] = []
                    for source in result.genres or []:
                        genre = self._get_genre(source=source, existing_map=genre_map)
                        genre_map[genre.source_id] = genre
                        updated_genres[genre.id] = genre
                        genre_ids.append(genre.id)

                    title = Title.create(
                        imdb_id=result.imdb_id,
                        tmdb_id=result.tmdb_id,
                        details=result.title_details,
                        genre_ids=genre_ids,
                        fetched_at=now,
                    )
                    new_titles.append(title)
                    title_by_tmdb[key] = title

                for source in sources.get(result.imdb_id, []):
                    source.map_title(title_id=title.id, attempted_at=now)
                    updated_sources.append(source)

            await uow.genre.save_many(updated_genres.values())
            await uow.title.save_many(new_titles)
            await uow.video_source.save_many(updated_sources)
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

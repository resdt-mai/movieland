from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional, Self

from shared.domain.value_objects import MovieId, ProviderMovieId, SourceId

from .value_objects import MovieData


@dataclass
class MovieSource:
    id: SourceId
    provider_movie_id: ProviderMovieId
    movie_id: Optional[MovieId]
    data: MovieData
    is_found: bool
    mapping_attempted_at: Optional[datetime]

    @classmethod
    def create(cls, provider_movie_id: ProviderMovieId, data: MovieData) -> Self:
        return cls(
            id=SourceId.new(),
            provider_movie_id=provider_movie_id,
            movie_id=None,
            data=data,
            is_found=True,
            mapping_attempted_at=None,
        )

    @property
    def is_active(self) -> bool:
        return self.is_found and bool(self.data.iframe_url)

    def update_data(self, new_data: MovieData) -> None:
        if new_data.key.imdb_id != self.data.key.imdb_id:
            self.movie_id = None
            self.mapping_attempted_at = None

        self.data = new_data

    def mark_found(self) -> None:
        self.is_found = True

    def mark_not_found(self) -> None:
        self.is_found = False

    def map_movie(self, movie_id: MovieId, attempted_at: datetime) -> None:
        self.movie_id = movie_id
        self.mapping_attempted_at = attempted_at

    def mark_unresolved(self, attempted_at: datetime) -> None:
        self.movie_id = None
        self.mapping_attempted_at = attempted_at

    def needs_mapping(self, now: datetime, retry_after: timedelta) -> bool:
        if self.data.key.imdb_id is None:
            return False

        attempted_at = self.mapping_attempted_at
        compared_to = now - retry_after
        return not attempted_at or attempted_at <= compared_to

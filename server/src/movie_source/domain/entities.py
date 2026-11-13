from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Self

from .value_objects import MovieId, MovieKey, ProviderMovieId, SourceId


@dataclass
class MovieSource:
    id: SourceId
    provider_movie_id: ProviderMovieId
    movie_id: Optional[MovieId]
    key: MovieKey
    is_active: bool
    mapping_attempted_at: Optional[datetime] = None

    @classmethod
    def create(cls, provider_movie_id: ProviderMovieId, key: MovieKey) -> Self:
        return cls(
            id=SourceId.new(),
            movie_id=None,
            key=key,
            provider_movie_id=provider_movie_id,
            is_active=True,
            mapping_attempted_at=None,
        )

    def update_key(self, new_key: MovieKey) -> None:
        if new_key.imdb_id != self.key.imdb_id:
            self.movie_id = None
            self.mapping_attempted_at = None

        self.key = MovieKey(imdb_id=new_key.imdb_id, kp_id=new_key.kp_id)

    def activate(self) -> None:
        self.is_active = True

    def deactivate(self) -> None:
        self.is_active = False

    def mark_mapping_attempted(self, at: datetime) -> None:
        self.mapping_attempted_at = at

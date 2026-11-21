from dataclasses import dataclass
from datetime import datetime
from typing import Self

from shared.domain.value_objects import GenreId, IMDBId, MovieId

from .value_objects import MovieDetails


@dataclass
class Movie:
    id: MovieId
    imdb_id: IMDBId
    details: MovieDetails
    genre_ids: list[GenreId]
    fetched_at: datetime

    @classmethod
    def create(
        cls,
        imdb_id: IMDBId,
        details: MovieDetails,
        genre_ids: list[GenreId],
        fetched_at: datetime,
    ) -> Self:
        return cls(
            id=MovieId.new(),
            imdb_id=imdb_id,
            details=details,
            genre_ids=genre_ids,
            fetched_at=fetched_at,
        )

    def update_details(self, new_details: MovieDetails, timestamp: datetime) -> None:
        self.details = new_details
        self.fetched_at = timestamp

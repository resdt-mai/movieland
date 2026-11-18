from dataclasses import dataclass
from datetime import datetime
from typing import Self

from shared.domain.value_objects import IMDBId, MovieId

from .value_objects import MovieData


@dataclass
class Movie:
    id: MovieId
    imdb_id: IMDBId
    data: MovieData
    fetched_at: datetime

    @classmethod
    def create(
        cls,
        imdb_id: IMDBId,
        movie_data: MovieData,
        fetched_at: datetime,
    ) -> Self:
        return cls(
            id=MovieId.new(),
            imdb_id=imdb_id,
            data=movie_data,
            fetched_at=fetched_at,
        )

    def update_data(self, new_data: MovieData, timestamp: datetime) -> None:
        self.data = new_data
        self.fetched_at = timestamp

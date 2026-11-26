from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Self

from shared.domain.value_objects import GenreId, IMDBId, TitleId

from .value_objects import TitleDetails


@dataclass
class Title:
    id: TitleId
    imdb_id: IMDBId
    tmdb_id: int
    details: TitleDetails
    genre_ids: list[GenreId]
    fetched_at: datetime

    @classmethod
    def create(
        cls,
        imdb_id: IMDBId,
        tmdb_id: int,
        details: TitleDetails,
        genre_ids: list[GenreId],
        fetched_at: datetime,
    ) -> Self:
        return cls(
            id=TitleId.new(),
            imdb_id=imdb_id,
            tmdb_id=tmdb_id,
            details=details,
            genre_ids=genre_ids,
            fetched_at=fetched_at,
        )

    def update_details(self, new_details: TitleDetails, timestamp: datetime) -> None:
        self.details = new_details
        self.fetched_at = timestamp

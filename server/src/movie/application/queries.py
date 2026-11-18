from dataclasses import dataclass
from typing import ClassVar

from shared.domain.value_objects import MovieId


@dataclass(frozen=True)
class MovieCardsQuery:
    _MAX_PAGE_SIZE: ClassVar[int] = 100

    page: int
    page_size: int

    def __post_init__(self) -> None:
        if self.page < 1:
            raise ValueError("Page number must start from 1")

        if self.page_size < 1:
            raise ValueError("Page size must be at least of 1 movie")

        if not 1 <= self.page_size <= self._MAX_PAGE_SIZE:
            raise ValueError(f"Page size must be from 1 to {self._MAX_PAGE_SIZE}")


@dataclass(frozen=True)
class MovieQuery:
    movie_id: MovieId

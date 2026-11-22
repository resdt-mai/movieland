from dataclasses import dataclass
from typing import ClassVar, Optional

from shared.domain.value_objects import GenreId, MovieId


@dataclass(frozen=True)
class MovieCardsQuery:
    _MAX_PAGE_SIZE: ClassVar[int] = 100

    page: int
    page_size: int
    genre_id: Optional[GenreId]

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


@dataclass(frozen=True)
class HeroQuery:
    count: int

    def __post_init__(self) -> None:
        if self.count < 1:
            raise ValueError("Hero count must be at least 1")


@dataclass(frozen=True)
class TopNQuery:
    n: int

    def __post_init__(self) -> None:
        if self.n < 1:
            raise ValueError("Top count must be at least 1")


@dataclass(frozen=True)
class SearchQuery:
    request: str
    response_size: int

    def __post_init__(self) -> None:
        if self.response_size < 1:
            raise ValueError("Search size must be at least 1")

        if not self.request.strip():
            raise ValueError("Request cannot be empty")

        object.__setattr__(self, "request", self.request.strip())

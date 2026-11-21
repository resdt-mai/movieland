from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional

from movie.domain.value_objects import MovieDetails
from shared.domain.value_objects import GenreSourceId, IMDBId, MovieId


class FetchStatusDto(Enum):
    SUCCESS = "SUCCESS"
    NOT_FOUND = "NOT_FOUND"
    FAILED = "FAILED"


@dataclass(frozen=True)
class GenreSourceDto:
    id: GenreSourceId
    name: str


@dataclass(frozen=True)
class FetchResultDto:
    imdb_id: IMDBId
    status: FetchStatusDto
    movie: Optional[MovieDetails] = None
    genres: Optional[list[GenreSourceDto]] = None
    error: Optional[str] = None


@dataclass(frozen=True)
class MovieCardDto:
    movie_id: MovieId
    title: str
    poster_path: Optional[str]

    def to_record(self) -> dict[str, Any]:
        return {
            "movie_id": self.movie_id.value,
            "title": self.title,
            "poster_path": self.poster_path,
        }


@dataclass(frozen=True)
class MovieCardsPaginationResultDto:
    items: list[MovieCardDto]
    total: int


@dataclass(frozen=True)
class MoviePlayerDto:
    title: Optional[str]
    iframe_url: str

    def to_record(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "iframe_url": self.iframe_url,
        }


@dataclass(frozen=True)
class MovieDetailsDto:
    movie_id: MovieId
    title: str
    original_title: str
    overview: Optional[str]
    poster_path: Optional[str]
    players: list[MoviePlayerDto]

    def to_record(self) -> dict[str, Any]:
        return {
            "movie_id": self.movie_id.value,
            "title": self.title,
            "original_title": self.original_title,
            "overview": self.overview,
            "poster_path": self.poster_path,
            "players": [p.to_record() for p in self.players],
        }


@dataclass(frozen=True)
class HeroSlideDto:
    movie_id: MovieId
    title: str
    overview: str
    poster_path: str

    def to_record(self) -> dict[str, Any]:
        return {
            "movie_id": self.movie_id.value,
            "title": self.title,
            "overview": self.overview,
            "poster_path": self.poster_path,
        }

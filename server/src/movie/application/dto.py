from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional

from movie.domain.value_objects import MovieData
from shared.domain.value_objects import IMDBId, MovieId


class FetchStatus(Enum):
    SUCCESS = "success"
    NOT_FOUND = "not_found"
    FAILED = "failed"


@dataclass(frozen=True)
class FetchResult:
    imdb_id: IMDBId
    status: FetchStatus
    movie: Optional[MovieData] = None
    error: Optional[str] = None


@dataclass(frozen=True)
class MovieCard:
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
class MovieCardsPaginationResult:
    items: list[MovieCard]
    total: int


@dataclass(frozen=True)
class MoviePlayer:
    title: Optional[str]
    iframe_url: str

    def to_record(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "iframe_url": self.iframe_url,
        }


@dataclass(frozen=True)
class MovieDetails:
    movie_id: MovieId
    title: str
    original_title: str
    overview: Optional[str]
    poster_path: Optional[str]
    players: list[MoviePlayer]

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
class HeroSlide:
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

from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional

from movie.domain.value_objects import MovieDetails
from shared.domain.value_objects import GenreId, GenreSourceId, IMDBId, MovieId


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
class GenreDto:
    id: GenreId
    name: str

    def to_record(self) -> dict[str, Any]:
        return {
            "id": self.id.value,
            "name": self.name,
        }


@dataclass(frozen=True)
class MovieCardDto:
    movie_id: MovieId
    title: str
    poster_path: Optional[str]
    year: Optional[int]
    genres: list[GenreDto]

    def to_record(self) -> dict[str, Any]:
        return {
            "movie_id": self.movie_id.value,
            "title": self.title,
            "poster_path": self.poster_path,
            "year": self.year,
            "genres": [g.to_record() for g in self.genres],
        }


@dataclass(frozen=True)
class HeroSlideDto:
    movie_id: MovieId
    title: str
    overview: str
    poster_path: str
    backdrop_path: str
    year: Optional[int]
    genres: list[GenreDto]

    def to_record(self) -> dict[str, Any]:
        return {
            "movie_id": self.movie_id.value,
            "title": self.title,
            "overview": self.overview,
            "poster_path": self.poster_path,
            "backdrop_path": self.backdrop_path,
            "year": self.year,
            "genres": [g.to_record() for g in self.genres],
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
    backdrop_path: Optional[str]
    year: Optional[int]
    genres: list[GenreDto]
    is_adult: bool
    budget: Optional[int]
    revenue: Optional[int]
    popularity: Optional[float]
    vote_average: Optional[float]
    vote_count: Optional[int]
    runtime: Optional[int]
    players: list[MoviePlayerDto]

    def to_record(self) -> dict[str, Any]:
        return {
            "movie_id": self.movie_id.value,
            "title": self.title,
            "original_title": self.original_title,
            "overview": self.overview,
            "poster_path": self.poster_path,
            "backdrop_path": self.backdrop_path,
            "year": self.year,
            "genres": [g.to_record() for g in self.genres],
            "is_adult": self.is_adult,
            "budget": self.budget,
            "revenue": self.revenue,
            "popularity": self.popularity,
            "vote_average": self.vote_average,
            "vote_count": self.vote_count,
            "runtime": self.runtime,
            "players": [p.to_record() for p in self.players],
        }

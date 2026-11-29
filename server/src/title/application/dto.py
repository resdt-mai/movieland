from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional

from shared.domain.value_objects import GenreId, GenreSourceId, IMDBId, TitleId
from title.domain.value_objects import TitleDetails, TitleType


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
    tmdb_id: Optional[int] = None
    title_details: Optional[TitleDetails] = None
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
class TitleCardDto:
    title_id: TitleId
    title_type: TitleType
    name: str
    poster_path: Optional[str]
    year: Optional[int]
    genres: list[GenreDto]

    def to_record(self) -> dict[str, Any]:
        return {
            "title_id": self.title_id.value,
            "title_type": self.title_type.value,
            "name": self.name,
            "poster_path": self.poster_path,
            "year": self.year,
            "genres": [g.to_record() for g in self.genres],
        }


@dataclass(frozen=True)
class HeroSlideDto:
    title_id: TitleId
    title_type: TitleType
    name: str
    overview: str
    poster_path: str
    backdrop_path: str
    year: Optional[int]
    genres: list[GenreDto]

    def to_record(self) -> dict[str, Any]:
        return {
            "title_id": self.title_id.value,
            "title_type": self.title_type.value,
            "name": self.name,
            "overview": self.overview,
            "poster_path": self.poster_path,
            "backdrop_path": self.backdrop_path,
            "year": self.year,
            "genres": [g.to_record() for g in self.genres],
        }


@dataclass(frozen=True)
class TitleCardsPaginationResultDto:
    items: list[TitleCardDto]
    total: int


@dataclass(frozen=True)
class PlayerDto:
    translation_title: Optional[str]
    iframe_url: str

    def to_record(self) -> dict[str, Any]:
        return {
            "translation_title": self.translation_title,
            "iframe_url": self.iframe_url,
        }


@dataclass(frozen=True)
class MovieDetailsDto:
    title_id: TitleId
    name: str
    original_name: str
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
    players: list[PlayerDto]

    def to_record(self) -> dict[str, Any]:
        return {
            "title_id": self.title_id.value,
            "name": self.name,
            "original_name": self.original_name,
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

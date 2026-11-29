from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Any, Optional

from series.domain.value_objects import Episode, SeasonDetails, SeasonKey
from shared.domain.value_objects import TitleId
from title.application.dto import GenreDto, PlayerDto
from title.domain.value_objects import TitleStatus


@dataclass(frozen=True)
class CandidateDto:
    key: SeasonKey
    tmdb_id: int


class FetchStatusDto(Enum):
    SUCCESS = "SUCCESS"
    NOT_FOUND = "NOT_FOUND"
    FAILED = "FAILED"


@dataclass(frozen=True)
class FetchResultDto:
    key: SeasonKey
    status: FetchStatusDto
    details: Optional[SeasonDetails] = None
    episodes: Optional[list[Episode]] = None
    error: Optional[str] = None


@dataclass(frozen=True)
class SeasonSummaryDto:
    number: int
    episode_count: int
    name: Optional[str]
    poster_path: Optional[str]

    def to_record(self) -> dict[str, Any]:
        return {
            "number": self.number,
            "episode_count": self.episode_count,
            "name": self.name,
            "poster_path": self.poster_path,
        }


@dataclass(frozen=True)
class SeriesDetailsDto:
    title_id: TitleId
    name: str
    original_name: str
    overview: Optional[str]
    poster_path: Optional[str]
    backdrop_path: Optional[str]
    year: Optional[int]
    genres: list[GenreDto]
    is_adult: bool
    status: TitleStatus
    popularity: Optional[float]
    vote_average: Optional[float]
    vote_count: Optional[int]
    runtime: Optional[int]
    seasons: list[SeasonSummaryDto]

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
            "status": self.status.value,
            "popularity": self.popularity,
            "vote_average": self.vote_average,
            "vote_count": self.vote_count,
            "runtime": self.runtime,
            "seasons": [s.to_record() for s in self.seasons],
        }


@dataclass(frozen=True)
class EpisodeListItemDto:
    number: int
    name: Optional[str]
    still_path: Optional[str]
    air_date: Optional[date]
    runtime: Optional[int]

    def to_record(self) -> dict[str, Any]:
        return {
            "number": self.number,
            "name": self.name,
            "still_path": self.still_path,
            "air_date": self.air_date,
            "runtime": self.runtime,
        }


@dataclass(frozen=True)
class EpisodeDetailsDto:
    number: int
    name: Optional[str]
    overview: Optional[str]
    still_path: Optional[str]
    air_date: Optional[date]
    runtime: Optional[int]
    players: list[PlayerDto]

    def to_record(self) -> dict[str, Any]:
        return {
            "number": self.number,
            "name": self.name,
            "overview": self.overview,
            "still_path": self.still_path,
            "air_date": self.air_date,
            "runtime": self.runtime,
            "players": [p.to_record() for p in self.players],
        }

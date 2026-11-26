from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Any, Optional


class TitleType(Enum):
    MOVIE = "MOVIE"
    TV_SERIES = "TV_SERIES"


class TitleStatus(Enum):
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"


@dataclass(frozen=True)
class TitleDetails:
    title_type: TitleType
    name: str
    original_name: str
    overview: Optional[str]
    poster_path: Optional[str]
    backdrop_path: Optional[str]
    is_adult: bool
    budget: Optional[int]
    revenue: Optional[int]
    title_status: TitleStatus
    popularity: Optional[float]
    vote_average: Optional[float]
    vote_count: Optional[int]
    release_date: Optional[date]
    runtime: Optional[int]

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Name cannot be empty")

        if not self.original_name.strip():
            raise ValueError("Original name cannot be empty")

        if self.budget is not None and self.budget < 0:
            raise ValueError("Budget cannot be negative")

        if self.revenue is not None and self.revenue < 0:
            raise ValueError("Revenue cannot be negative")

        if self.popularity is not None and self.popularity < 0:
            raise ValueError("Popularity cannot be negative")

        if self.vote_average is not None and not 0 <= self.vote_average <= 100:
            raise ValueError("Vote average must be from 0 to 100%")

        if self.vote_count is not None and self.vote_count < 0:
            raise ValueError("Vote count cannot be negative")

        if self.runtime is not None and self.runtime < 0:
            raise ValueError("Runtime cannot be negative")

        self._setattr("name", self.name.strip())
        self._setattr("original_name", self.original_name.strip())
        self._setattr("overview", self._clean_string(self.overview))
        self._setattr("poster_path", self._clean_string(self.poster_path))
        self._setattr("backdrop_path", self._clean_string(self.backdrop_path))

    @staticmethod
    def _clean_string(string: Optional[str]) -> Optional[str]:
        if string is None or not string.strip():
            return None

        return string.strip()

    def _setattr(self, name: str, value: Any) -> None:
        object.__setattr__(self, name, value)

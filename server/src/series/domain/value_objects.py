from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Optional

from shared.domain.value_objects import TitleId


class SeasonStatus(Enum):
    FETCHED = "FETCHED"
    NOT_FOUND = "NOT_FOUND"


@dataclass(frozen=True)
class SeasonKey:
    title_id: TitleId
    number: int


def _clean(value: Optional[str]) -> Optional[str]:
    if value is None or not value.strip():
        return None
    return value.strip()


@dataclass(frozen=True)
class SeasonDetails:
    name: Optional[str]
    overview: Optional[str]
    poster_path: Optional[str]
    air_date: Optional[date]

    def __post_init__(self) -> None:
        object.__setattr__(self, "name", _clean(self.name))
        object.__setattr__(self, "overview", _clean(self.overview))
        object.__setattr__(self, "poster_path", _clean(self.poster_path))


@dataclass(frozen=True)
class Episode:
    number: int
    name: Optional[str]
    overview: Optional[str]
    still_path: Optional[str]
    air_date: Optional[date]
    runtime: Optional[int]

    def __post_init__(self) -> None:
        if self.number < 0:
            raise ValueError("Episode number cannot be negative")

        if self.runtime is not None and self.runtime < 0:
            raise ValueError("Runtime cannot be negative")

        object.__setattr__(self, "name", _clean(self.name))
        object.__setattr__(self, "overview", _clean(self.overview))
        object.__setattr__(self, "still_path", _clean(self.still_path))

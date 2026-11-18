from dataclasses import dataclass
from enum import Enum
from typing import Optional

from movie.domain.value_objects import MovieData
from shared.domain.value_objects import IMDBId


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

from dataclasses import dataclass
from typing import Optional

from shared.domain.value_objects import IMDBId, KinoPoiskId


@dataclass(frozen=True)
class MovieKey:
    imdb_id: Optional[IMDBId]
    kp_id: Optional[KinoPoiskId]

    def __post_init__(self) -> None:
        ids = (self.imdb_id, self.kp_id)
        if all(not id for id in ids):
            raise ValueError("Key cannot be fully empty")


@dataclass(frozen=True)
class MovieData:
    key: MovieKey
    translation_title: Optional[str]
    iframe_url: Optional[str]

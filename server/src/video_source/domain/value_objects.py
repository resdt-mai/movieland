from dataclasses import dataclass
from typing import Optional

from shared.domain.value_objects import IMDBId, KinoPoiskId


@dataclass(frozen=True)
class TitleKey:
    imdb_id: Optional[IMDBId]
    kp_id: Optional[KinoPoiskId]

    def __post_init__(self) -> None:
        ids = (self.imdb_id, self.kp_id)
        if all(not id for id in ids):
            raise ValueError("Key cannot be fully empty")


@dataclass(frozen=True)
class VideoSourceData:
    title_key: TitleKey
    translation_title: Optional[str]
    iframe_url: Optional[str]

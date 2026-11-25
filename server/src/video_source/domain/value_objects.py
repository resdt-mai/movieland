from dataclasses import dataclass
from typing import Optional

from shared.domain.value_objects import IMDBId


@dataclass(frozen=True)
class VideoSourceData:
    imdb_id: IMDBId
    translation_title: Optional[str]
    iframe_url: str

from dataclasses import dataclass
from typing import Optional

from shared.domain.value_objects import ExternalVideoSourceId, IMDBId


@dataclass(frozen=True)
class VideoSourceKey:
    external_id: ExternalVideoSourceId
    season_number: Optional[int]
    episode_number: Optional[int]

    def __post_init__(self) -> None:
        has_season = self.season_number is not None
        has_episode = self.episode_number is not None
        if has_season != has_episode:
            raise ValueError("Both season and episode must be either empty or filled")

        if self.season_number is not None and self.season_number < 0:
            raise ValueError("Season number cannot be negative")

        if self.episode_number is not None and self.episode_number < 0:
            raise ValueError("Episode number cannot be negative")


@dataclass(frozen=True)
class VideoSourceData:
    imdb_id: IMDBId
    translation_title: Optional[str]
    iframe_url: str

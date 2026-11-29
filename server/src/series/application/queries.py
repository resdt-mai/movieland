from dataclasses import dataclass

from shared.domain.value_objects import TitleId


@dataclass(frozen=True)
class SeriesQuery:
    title_id: TitleId


@dataclass(frozen=True)
class SeasonEpisodesQuery:
    title_id: TitleId
    season_number: int


@dataclass(frozen=True)
class EpisodeQuery:
    title_id: TitleId
    season_number: int
    episode_number: int

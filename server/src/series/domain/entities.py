from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, Optional, Self

from shared.domain.value_objects import SeasonId, TitleId

from .value_objects import Episode, SeasonDetails, SeasonKey, SeasonStatus


@dataclass
class Season:
    id: SeasonId
    title_id: TitleId
    number: int
    status: SeasonStatus
    details: Optional[SeasonDetails]
    episodes: list[Episode]
    fetched_at: datetime

    def __post_init__(self) -> None:
        if self.number < 0:
            raise ValueError("Season number cannot be negative")

        if self.status is SeasonStatus.NOT_FOUND and (self.details or self.episodes):
            raise ValueError("Not found season cannot have details or episodes")

        self._ensure_unique_episodes(self.episodes)

    @classmethod
    def create_fetched(
        cls,
        title_id: TitleId,
        number: int,
        details: SeasonDetails,
        episodes: Iterable[Episode],
        fetched_at: datetime,
    ) -> Self:
        return cls(
            id=SeasonId.new(),
            title_id=title_id,
            number=number,
            status=SeasonStatus.FETCHED,
            details=details,
            episodes=list(episodes),
            fetched_at=fetched_at,
        )

    @classmethod
    def create_not_found(
        cls,
        title_id: TitleId,
        number: int,
        fetched_at: datetime,
    ) -> Self:
        return cls(
            id=SeasonId.new(),
            title_id=title_id,
            number=number,
            status=SeasonStatus.NOT_FOUND,
            details=None,
            episodes=[],
            fetched_at=fetched_at,
        )

    @property
    def key(self) -> SeasonKey:
        return SeasonKey(title_id=self.title_id, number=self.number)

    def refresh(
        self,
        details: SeasonDetails,
        episodes: Iterable[Episode],
        fetched_at: datetime,
    ) -> None:
        episodes = list(episodes)
        self._ensure_unique_episodes(episodes)

        self.status = SeasonStatus.FETCHED
        self.details = details
        self.episodes = episodes
        self.fetched_at = fetched_at

    def mark_not_found(self, attempted_at: datetime) -> None:
        self.fetched_at = attempted_at

    @staticmethod
    def _ensure_unique_episodes(episodes: list[Episode]) -> None:
        numbers = [episode.number for episode in episodes]
        if len(numbers) != len(set(numbers)):
            raise ValueError("Episode numbers must be unique within a season")

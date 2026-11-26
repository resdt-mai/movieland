from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional, Self

from shared.domain.value_objects import TitleId, VideoSourceId

from .value_objects import VideoSourceData, VideoSourceKey


@dataclass
class VideoSource:
    id: VideoSourceId
    key: VideoSourceKey
    title_id: Optional[TitleId]
    data: VideoSourceData
    is_active: bool
    mapping_attempted_at: Optional[datetime]

    @classmethod
    def create(cls, key: VideoSourceKey, data: VideoSourceData) -> Self:
        return cls(
            id=VideoSourceId.new(),
            key=key,
            title_id=None,
            data=data,
            is_active=True,
            mapping_attempted_at=None,
        )

    def update_data(self, new_data: VideoSourceData) -> None:
        if new_data.imdb_id != self.data.imdb_id:
            self.title_id = None
            self.mapping_attempted_at = None

        self.data = new_data

    def activate(self) -> None:
        self.is_active = True

    def map_title(self, title_id: TitleId, attempted_at: datetime) -> None:
        self.title_id = title_id
        self.mapping_attempted_at = attempted_at

    def mark_unresolved(self, attempted_at: datetime) -> None:
        self.title_id = None
        self.mapping_attempted_at = attempted_at

    def needs_mapping(self, now: datetime, retry_after: timedelta) -> bool:
        attempted_at = self.mapping_attempted_at
        compared_to = now - retry_after
        return not attempted_at or attempted_at <= compared_to

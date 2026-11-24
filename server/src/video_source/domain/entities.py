from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional, Self

from shared.domain.value_objects import ExternalVideoSourceId, TitleId, VideoSourceId

from .value_objects import VideoSourceData


@dataclass
class VideoSource:
    id: VideoSourceId
    external_id: ExternalVideoSourceId
    title_id: Optional[TitleId]
    data: VideoSourceData
    is_found: bool
    mapping_attempted_at: Optional[datetime]

    @classmethod
    def create(cls, external_id: ExternalVideoSourceId, data: VideoSourceData) -> Self:
        return cls(
            id=VideoSourceId.new(),
            external_id=external_id,
            title_id=None,
            data=data,
            is_found=True,
            mapping_attempted_at=None,
        )

    @property
    def is_active(self) -> bool:
        return self.is_found and bool(self.data.iframe_url)

    def update_data(self, new_data: VideoSourceData) -> None:
        if new_data.title_key.imdb_id != self.data.title_key.imdb_id:
            self.title_id = None
            self.mapping_attempted_at = None

        self.data = new_data

    def mark_found(self) -> None:
        self.is_found = True

    def mark_not_found(self) -> None:
        self.is_found = False

    def map_title(self, title_id: TitleId, attempted_at: datetime) -> None:
        self.title_id = title_id
        self.mapping_attempted_at = attempted_at

    def mark_unresolved(self, attempted_at: datetime) -> None:
        self.title_id = None
        self.mapping_attempted_at = attempted_at

    def needs_mapping(self, now: datetime, retry_after: timedelta) -> bool:
        if self.data.title_key.imdb_id is None:
            return False

        attempted_at = self.mapping_attempted_at
        compared_to = now - retry_after
        return not attempted_at or attempted_at <= compared_to

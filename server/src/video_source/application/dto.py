from dataclasses import dataclass

from video_source.domain.value_objects import VideoSourceData, VideoSourceKey


@dataclass(frozen=True)
class ExternalVideoSourceDto:
    key: VideoSourceKey
    data: VideoSourceData

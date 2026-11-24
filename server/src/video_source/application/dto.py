from dataclasses import dataclass

from shared.domain.value_objects import ExternalVideoSourceId
from video_source.domain.value_objects import VideoSourceData


@dataclass(frozen=True)
class ExternalVideoSourceDto:
    external_id: ExternalVideoSourceId
    data: VideoSourceData

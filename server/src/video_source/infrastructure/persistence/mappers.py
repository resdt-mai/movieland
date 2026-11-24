from typing import Any
from uuid import UUID

from shared.domain.value_objects import ExternalVideoSourceId, TitleId, VideoSourceId
from shared.infrastructure.persistence.tables import VideoSourcesTable
from video_source.domain.entities import VideoSource
from video_source.domain.value_objects import (
    IMDBId,
    KinoPoiskId,
    TitleKey,
    VideoSourceData,
)


class VideoSourceMapper:

    @staticmethod
    def to_domain(row: VideoSourcesTable) -> VideoSource:
        return VideoSource(
            id=VideoSourceId(str(row.id)),
            external_id=ExternalVideoSourceId(row.provider_movie_id),
            title_id=TitleId(str(row.movie_id)) if row.movie_id else None,
            data=VideoSourceData(
                title_key=TitleKey(
                    imdb_id=IMDBId(row.imdb_id) if row.imdb_id else None,
                    kp_id=KinoPoiskId(row.kp_id) if row.kp_id else None,
                ),
                translation_title=row.translation_title,
                iframe_url=row.iframe_url,
            ),
            is_found=row.is_active,
            mapping_attempted_at=row.mapping_attempted_at,
        )

    @staticmethod
    def to_row_values(source: VideoSource) -> dict[str, Any]:
        return {
            "id": UUID(source.id.value),
            "provider_movie_id": source.external_id.value,
            "movie_id": UUID(source.title_id.value) if source.title_id else None,
            "imdb_id": (
                source.data.title_key.imdb_id.value
                if source.data.title_key.imdb_id
                else None
            ),
            "kp_id": (
                source.data.title_key.kp_id.value
                if source.data.title_key.kp_id
                else None
            ),
            "translation_title": source.data.translation_title,
            "iframe_url": source.data.iframe_url,
            "is_active": source.is_active,
            "mapping_attempted_at": source.mapping_attempted_at,
        }

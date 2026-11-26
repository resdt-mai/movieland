from typing import Any
from uuid import UUID

from shared.domain.value_objects import ExternalVideoSourceId, TitleId, VideoSourceId
from shared.infrastructure.persistence.tables import VideoSourcesTable
from video_source.domain.entities import VideoSource
from video_source.domain.value_objects import IMDBId, VideoSourceData, VideoSourceKey


class VideoSourceMapper:

    @staticmethod
    def to_domain(row: VideoSourcesTable) -> VideoSource:
        return VideoSource(
            id=VideoSourceId(str(row.id)),
            key=VideoSourceKey(
                external_id=ExternalVideoSourceId(row.external_id),
                season_number=row.season_number,
                episode_number=row.episode_number,
            ),
            title_id=TitleId(str(row.title_id)) if row.title_id else None,
            data=VideoSourceData(
                imdb_id=IMDBId(row.imdb_id),
                translation_title=row.translation_title,
                iframe_url=row.iframe_url,
            ),
            is_active=row.is_active,
            mapping_attempted_at=row.mapping_attempted_at,
        )

    @staticmethod
    def to_row_values(source: VideoSource) -> dict[str, Any]:
        return {
            "id": UUID(source.id.value),
            "external_id": source.key.external_id.value,
            "title_id": UUID(source.title_id.value) if source.title_id else None,
            "imdb_id": source.data.imdb_id.value,
            "season_number": source.key.season_number,
            "episode_number": source.key.episode_number,
            "translation_title": source.data.translation_title,
            "iframe_url": source.data.iframe_url,
            "is_active": source.is_active,
            "mapping_attempted_at": source.mapping_attempted_at,
        }

from typing import Any
from uuid import UUID

from movie_source.domain.entities import MovieSource
from movie_source.domain.value_objects import IMDBId, KinoPoiskId, MovieKey
from shared.domain.value_objects import MovieId, ProviderMovieId, SourceId
from shared.infrastructure.persistence.tables import MovieSourcesTable


class MovieSourceMapper:

    @staticmethod
    def to_domain(row: MovieSourcesTable) -> MovieSource:
        return MovieSource(
            id=SourceId(row.id.hex),
            provider_movie_id=ProviderMovieId(row.provider_movie_id),
            movie_id=MovieId(row.movie_id.hex) if row.movie_id else None,
            key=MovieKey(
                imdb_id=IMDBId(row.imdb_id) if row.imdb_id else None,
                kp_id=KinoPoiskId(row.kp_id) if row.kp_id else None,
            ),
            is_active=row.is_active,
            mapping_attempted_at=row.mapping_attempted_at,
        )

    @staticmethod
    def to_row_values(source: MovieSource) -> dict[str, Any]:
        return {
            "id": UUID(source.id.value),
            "provider_movie_id": source.provider_movie_id.value,
            "movie_id": UUID(source.movie_id.value) if source.movie_id else None,
            "imdb_id": source.key.imdb_id.value if source.key.imdb_id else None,
            "kp_id": source.key.kp_id.value if source.key.kp_id else None,
            "is_active": source.is_active,
            "mapping_attempted_at": source.mapping_attempted_at,
        }

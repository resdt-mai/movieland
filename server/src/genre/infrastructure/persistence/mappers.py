from typing import Any
from uuid import UUID

from genre.domain.entities import Genre
from shared.domain.value_objects import GenreId, GenreSourceId
from shared.infrastructure.persistence.tables import GenresTable


class GenreMapper:

    @staticmethod
    def to_domain(row: GenresTable) -> Genre:
        return Genre(
            id=GenreId(str(row.id)),
            source_id=GenreSourceId(row.source_id),
            name=row.name,
        )

    @staticmethod
    def to_row(genre: Genre) -> dict[str, Any]:
        return {
            "id": UUID(genre.id.value),
            "source_id": genre.source_id.value,
            "name": genre.name,
        }

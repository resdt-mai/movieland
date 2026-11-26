from typing import Any, Iterable
from uuid import UUID

from shared.domain.value_objects import GenreId, IMDBId, TitleId
from shared.infrastructure.persistence.tables import TitlesTable
from title.domain.entities import Title
from title.domain.value_objects import TitleDetails, TitleStatus, TitleType


class TitleMapper:

    @staticmethod
    def to_domain(row: TitlesTable, genre_ids: Iterable[UUID]) -> Title:
        return Title(
            id=TitleId(str(row.id)),
            imdb_id=IMDBId(row.imdb_id),
            tmdb_id=row.tmdb_id,
            details=TitleDetails(
                title_type=TitleType(row.title_type),
                name=row.name,
                original_name=row.original_name,
                overview=row.overview,
                poster_path=row.poster_path,
                backdrop_path=row.backdrop_path,
                is_adult=row.is_adult,
                budget=row.budget,
                revenue=row.revenue,
                title_status=TitleStatus(row.status),
                popularity=row.popularity,
                vote_average=row.vote_average,
                vote_count=row.vote_count,
                release_date=row.release_date,
                runtime=row.runtime,
            ),
            genre_ids=[GenreId(str(id)) for id in genre_ids],
            fetched_at=row.fetched_at,
        )

    @staticmethod
    def to_row(title: Title) -> dict[str, Any]:
        return {
            "id": UUID(title.id.value),
            "imdb_id": title.imdb_id.value,
            "tmdb_id": title.tmdb_id,
            "title_type": title.details.title_type.value,
            "name": title.details.name,
            "original_name": title.details.original_name,
            "overview": title.details.overview,
            "poster_path": title.details.poster_path,
            "backdrop_path": title.details.backdrop_path,
            "is_adult": title.details.is_adult,
            "budget": title.details.budget,
            "revenue": title.details.revenue,
            "status": title.details.title_status.value,
            "popularity": title.details.popularity,
            "vote_average": title.details.vote_average,
            "vote_count": title.details.vote_count,
            "release_date": title.details.release_date,
            "runtime": title.details.runtime,
            "fetched_at": title.fetched_at,
        }

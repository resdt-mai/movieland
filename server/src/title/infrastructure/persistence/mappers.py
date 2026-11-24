from typing import Any, Iterable
from uuid import UUID

from shared.domain.value_objects import GenreId, IMDBId, TitleId
from shared.infrastructure.persistence.tables import TitlesTable
from title.domain.entities import Title
from title.domain.value_objects import TitleDetails


class TitleMapper:

    @staticmethod
    def to_domain(row: TitlesTable, genre_ids: Iterable[UUID]) -> Title:
        return Title(
            id=TitleId(str(row.id)),
            imdb_id=IMDBId(row.imdb_id),
            details=TitleDetails(
                name=row.title,
                original_name=row.original_title,
                overview=row.overview,
                poster_path=row.poster_path,
                backdrop_path=row.backdrop_path,
                is_adult=row.is_adult,
                budget=row.budget,
                revenue=row.revenue,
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
            "title": title.details.name,
            "original_title": title.details.original_name,
            "overview": title.details.overview,
            "poster_path": title.details.poster_path,
            "backdrop_path": title.details.backdrop_path,
            "is_adult": title.details.is_adult,
            "budget": title.details.budget,
            "revenue": title.details.revenue,
            "popularity": title.details.popularity,
            "vote_average": title.details.vote_average,
            "vote_count": title.details.vote_count,
            "release_date": title.details.release_date,
            "runtime": title.details.runtime,
            "fetched_at": title.fetched_at,
        }

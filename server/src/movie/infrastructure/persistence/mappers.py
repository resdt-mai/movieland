from typing import Any, Iterable
from uuid import UUID

from movie.domain.entities import Movie
from movie.domain.value_objects import MovieDetails
from shared.domain.value_objects import GenreId, IMDBId, MovieId
from shared.infrastructure.persistence.tables import MoviesTable


class MovieMapper:

    @staticmethod
    def to_domain(row: MoviesTable, genre_ids: Iterable[UUID]) -> Movie:
        return Movie(
            id=MovieId(str(row.id)),
            imdb_id=IMDBId(row.imdb_id),
            details=MovieDetails(
                title=row.title,
                original_title=row.original_title,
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
    def to_row(movie: Movie) -> dict[str, Any]:
        return {
            "id": UUID(movie.id.value),
            "imdb_id": movie.imdb_id.value,
            "title": movie.details.title,
            "original_title": movie.details.original_title,
            "overview": movie.details.overview,
            "poster_path": movie.details.poster_path,
            "backdrop_path": movie.details.backdrop_path,
            "is_adult": movie.details.is_adult,
            "budget": movie.details.budget,
            "revenue": movie.details.revenue,
            "popularity": movie.details.popularity,
            "vote_average": movie.details.vote_average,
            "vote_count": movie.details.vote_count,
            "release_date": movie.details.release_date,
            "runtime": movie.details.runtime,
            "fetched_at": movie.fetched_at,
        }

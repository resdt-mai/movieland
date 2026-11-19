from uuid import UUID

from movie.domain.entities import Movie
from movie.domain.value_objects import MovieDetails
from shared.domain.value_objects import IMDBId, MovieId
from shared.infrastructure.persistence.tables import MoviesTable


class MovieMapper:

    @staticmethod
    def to_domain(row: MoviesTable) -> Movie:
        return Movie(
            id=MovieId(str(row.id)),
            imdb_id=IMDBId(row.imdb_id),
            details=MovieDetails(
                title=row.title,
                original_title=row.original_title,
                overview=row.overview,
                poster_path=row.poster_path,
            ),
            fetched_at=row.fetched_at,
        )

    @staticmethod
    def to_row(movie: Movie) -> dict:
        return {
            "id": UUID(movie.id.value),
            "imdb_id": movie.imdb_id.value,
            "title": movie.details.title,
            "original_title": movie.details.original_title,
            "overview": movie.details.overview,
            "poster_path": movie.details.poster_path,
            "fetched_at": movie.fetched_at,
        }

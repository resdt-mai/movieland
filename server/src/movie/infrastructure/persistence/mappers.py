from uuid import UUID

from movie.domain.entities import Movie
from movie.domain.value_objects import MovieData
from shared.domain.value_objects import IMDBId, MovieId
from shared.infrastructure.persistence.tables import MoviesTable


class MovieMapper:

    @staticmethod
    def to_domain(row: MoviesTable) -> Movie:
        return Movie(
            id=MovieId(str(row.id)),
            imdb_id=IMDBId(row.imdb_id),
            data=MovieData(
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
            "title": movie.data.title,
            "original_title": movie.data.original_title,
            "overview": movie.data.overview,
            "poster_path": movie.data.poster_path,
            "fetched_at": movie.fetched_at,
        }

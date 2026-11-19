from dataclasses import dataclass

from movie_source.domain.value_objects import MovieData
from shared.domain.value_objects import ProviderMovieId


@dataclass(frozen=True)
class ProviderMovieData:
    movie_id: ProviderMovieId
    data: MovieData

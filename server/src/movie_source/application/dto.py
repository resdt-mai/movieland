from dataclasses import dataclass

from movie_source.domain.value_objects import MovieKey
from shared.domain.value_objects import ProviderMovieId


@dataclass(frozen=True)
class ProviderMovieData:
    movie_id: ProviderMovieId
    key: MovieKey


@dataclass(frozen=True)
class UpdateReport:
    got_from_provider: int
    active_before: int
    active_after: int
    added: int
    activated: int
    deactivated: int

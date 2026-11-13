import uuid
from dataclasses import dataclass
from typing import Optional, Self

from shared.domain.value_objects import ComplexId


class MovieId(ComplexId):

    @classmethod
    def new(cls) -> Self:
        return cls(uuid.uuid4().hex)


class SourceId(ComplexId):

    @classmethod
    def new(cls) -> Self:
        return cls(uuid.uuid4().hex)


class ProviderMovieId(ComplexId):

    @classmethod
    def new(cls) -> Self:
        raise NotImplementedError


class IMDBId(ComplexId):

    @classmethod
    def new(cls) -> Self:
        return cls(uuid.uuid4().hex)


class KinoPoiskId(ComplexId):

    @classmethod
    def new(cls) -> Self:
        return cls(uuid.uuid4().hex)


@dataclass(frozen=True)
class MovieKey:
    imdb_id: Optional[IMDBId]
    kp_id: Optional[KinoPoiskId]

    def __post_init__(self) -> None:
        ids = (self.imdb_id, self.kp_id)
        if all(not id for id in ids):
            raise ValueError("Key cannot be fully empty")

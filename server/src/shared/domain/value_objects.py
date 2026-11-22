import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True, slots=True)
class ComplexId(ABC):
    value: str

    @classmethod
    @abstractmethod
    def new(cls) -> Self: ...

    def __post_init__(self) -> None:
        if not self.value.strip():
            raise ValueError("Value cannot be empty")

        object.__setattr__(self, "value", self.value.strip())


class MovieId(ComplexId):

    @classmethod
    def new(cls) -> Self:
        return cls(str(uuid.uuid4()))


class GenreId(ComplexId):

    @classmethod
    def new(cls) -> Self:
        return cls(str(uuid.uuid4()))


class GenreSourceId(ComplexId):

    @classmethod
    def new(cls) -> Self:
        raise NotImplementedError


class SourceId(ComplexId):

    @classmethod
    def new(cls) -> Self:
        return cls(str(uuid.uuid4()))


class ProviderMovieId(ComplexId):

    @classmethod
    def new(cls) -> Self:
        raise NotImplementedError


class IMDBId(ComplexId):

    @classmethod
    def new(cls) -> Self:
        return cls(str(uuid.uuid4()))


class KinoPoiskId(ComplexId):

    @classmethod
    def new(cls) -> Self:
        return cls(str(uuid.uuid4()))

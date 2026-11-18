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

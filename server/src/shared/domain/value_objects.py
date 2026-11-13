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

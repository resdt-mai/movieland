from dataclasses import dataclass
from typing import Self

from shared.domain.value_objects import GenreId, GenreSourceId


@dataclass
class Genre:
    id: GenreId
    source_id: GenreSourceId
    name: str

    @classmethod
    def create(cls, source_id: GenreSourceId, name: str) -> Self:
        if not name.strip():
            raise ValueError("Name must be present")

        return cls(id=GenreId.new(), source_id=source_id, name=name.strip())

    def update(self, new_name: str) -> None:
        if not new_name.strip():
            raise ValueError("Name must be present")

        self.name = new_name.strip()

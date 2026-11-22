from dataclasses import dataclass
from typing import Any

from shared.domain.value_objects import GenreId


@dataclass(frozen=True)
class GenreDto:
    id: GenreId
    name: str

    def to_record(self) -> dict[str, Any]:
        return {
            "id": self.id.value,
            "name": self.name,
        }

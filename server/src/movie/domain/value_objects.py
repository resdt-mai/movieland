from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class MovieDetails:
    title: str
    original_title: str
    overview: Optional[str]
    poster_path: Optional[str]

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValueError("Title cannot be empty")

        if not self.original_title.strip():
            raise ValueError("Original title cannot be empty")

        object.__setattr__(self, "title", self.title.strip())
        object.__setattr__(self, "original_title", self.original_title.strip())
        object.__setattr__(self, "overview", self._clean_string(self.overview))
        object.__setattr__(self, "poster_path", self._clean_string(self.poster_path))

    @staticmethod
    def _clean_string(string: Optional[str]) -> Optional[str]:
        if string is None or not string.strip():
            return None

        return string.strip()

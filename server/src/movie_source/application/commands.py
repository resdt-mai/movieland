from dataclasses import dataclass


@dataclass(frozen=True)
class UpdateSourcesCommand:
    degradation_coefficient: float

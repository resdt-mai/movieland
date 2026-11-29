from datetime import datetime, timedelta
from typing import Iterable, Protocol

from .dto import CandidateDto, FetchResultDto


class ISeasonCandidateService(Protocol):

    async def find(
        self,
        now: datetime,
        running_cooldown: timedelta,
        completed_cooldown: timedelta,
    ) -> list[CandidateDto]: ...


class ISeasonService(Protocol):

    async def fetch_seasons(
        self, candidates: Iterable[CandidateDto]
    ) -> list[FetchResultDto]: ...

from typing import Any, Iterable
from uuid import UUID

from series.domain.entities import Season
from series.domain.value_objects import Episode, SeasonDetails, SeasonStatus
from shared.domain.value_objects import SeasonId, TitleId
from shared.infrastructure.persistence.tables import EpisodesTable, SeasonsTable


class SeasonMapper:

    @staticmethod
    def to_domain(row: SeasonsTable, episode_rows: Iterable[EpisodesTable]) -> Season:
        status = SeasonStatus(row.status)

        details = None
        if status is SeasonStatus.FETCHED:
            details = SeasonDetails(
                name=row.name,
                overview=row.overview,
                poster_path=row.poster_path,
                air_date=row.air_date,
            )

        episodes = []
        for episode_row in episode_rows:
            episode = Episode(
                number=episode_row.episode_number,
                name=episode_row.name,
                overview=episode_row.overview,
                still_path=episode_row.still_path,
                air_date=episode_row.air_date,
                runtime=episode_row.runtime,
            )
            episodes.append(episode)
        episodes.sort(key=lambda episode: episode.number)

        return Season(
            id=SeasonId(str(row.id)),
            title_id=TitleId(str(row.title_id)),
            number=row.season_number,
            status=status,
            details=details,
            episodes=episodes,
            fetched_at=row.fetched_at,
        )

    @staticmethod
    def to_row_values(season: Season) -> dict[str, Any]:
        details = season.details
        return {
            "id": UUID(season.id.value),
            "title_id": UUID(season.title_id.value),
            "season_number": season.number,
            "status": season.status.value,
            "name": details.name if details else None,
            "overview": details.overview if details else None,
            "poster_path": details.poster_path if details else None,
            "air_date": details.air_date if details else None,
            "fetched_at": season.fetched_at,
        }

    @staticmethod
    def to_episode_values(season: Season) -> list[dict[str, Any]]:
        season_id = UUID(season.id.value)
        return [
            {
                "season_id": season_id,
                "episode_number": e.number,
                "name": e.name,
                "overview": e.overview,
                "still_path": e.still_path,
                "air_date": e.air_date,
                "runtime": e.runtime,
            }
            for e in season.episodes
        ]

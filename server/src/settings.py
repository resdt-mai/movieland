import os
from dataclasses import dataclass
from datetime import timedelta


@dataclass(frozen=True, slots=True)
class Settings:
    log_level: str = "INFO"
    scheduler_interval: timedelta = timedelta(weeks=1)

    database_url: str = os.environ["DB_URL"]
    db_pool_size: int = 10
    db_max_overflow: int = 5

    provider_base_url: str = os.environ["PROVIDER_BASE_URL"]
    provider_api_key: str = os.environ["PROVIDER_API_KEY"]
    provider_connect_timeout: float = 5.0
    provider_read_timeout: float = 30.0
    provider_page_size: int = 100
    provider_degradation_coefficient: float = 0.3
    provider_max_attempts: int = 3

    tmdb_base_url: str = os.environ["TMDB_BASE_URL"]
    tmdb_api_token: str = os.environ["TMDB_API_TOKEN"]
    tmdb_retry_period: timedelta = timedelta(weeks=2)

    series_running_cooldown: timedelta = timedelta(days=1)
    series_completed_cooldown: timedelta = timedelta(weeks=2)

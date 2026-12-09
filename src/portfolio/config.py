"""Settings read from the environment (SDC-06, BEH-08)."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_url: str | None
    auth_token_key: str | None
    directory_path: str
    request_timeout_s: int
    sync_max_age_hours: int
    usage_retention_days: int
    stale_alert_interval_s: int


def load_settings() -> Settings:
    """Read settings at call time so tests can change the environment."""
    env = os.environ
    return Settings(
        database_url=env.get("DATABASE_URL"),
        auth_token_key=env.get("AUTH_TOKEN_KEY"),
        directory_path=env.get("DIRECTORY_PATH", "tests/fixtures/directory.json"),
        request_timeout_s=int(env.get("REQUEST_TIMEOUT_S", "10")),
        sync_max_age_hours=int(env.get("SYNC_MAX_AGE_HOURS", "24")),
        usage_retention_days=int(env.get("USAGE_RETENTION_DAYS", "400")),
        stale_alert_interval_s=int(env.get("STALE_ALERT_INTERVAL_S", "900")),
    )

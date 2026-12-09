"""TSK-W1-01: settings are read from the environment with the spec defaults."""
import pytest

from portfolio.config import Settings, load_settings

ENV_KEYS = [
    "DATABASE_URL", "REQUEST_TIMEOUT_S", "SYNC_MAX_AGE_HOURS", "USAGE_RETENTION_DAYS",
    "AUTH_TOKEN_KEY", "DIRECTORY_PATH", "STALE_ALERT_INTERVAL_S",
]


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for key in ENV_KEYS:
        monkeypatch.delenv(key, raising=False)


def test_defaults():
    s = load_settings()
    assert isinstance(s, Settings)
    assert s.request_timeout_s == 10
    assert s.sync_max_age_hours == 24
    assert s.usage_retention_days == 400
    assert s.directory_path == "tests/fixtures/directory.json"
    assert s.stale_alert_interval_s == 900
    assert s.database_url is None
    assert s.auth_token_key is None


def test_reads_environment(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite://")
    monkeypatch.setenv("REQUEST_TIMEOUT_S", "3")
    monkeypatch.setenv("SYNC_MAX_AGE_HOURS", "1")
    monkeypatch.setenv("USAGE_RETENTION_DAYS", "30")
    monkeypatch.setenv("AUTH_TOKEN_KEY", "k")
    monkeypatch.setenv("DIRECTORY_PATH", "/tmp/d.json")
    monkeypatch.setenv("STALE_ALERT_INTERVAL_S", "5")
    s = load_settings()
    assert (s.database_url, s.auth_token_key, s.directory_path) == ("sqlite://", "k", "/tmp/d.json")
    assert (s.request_timeout_s, s.sync_max_age_hours) == (3, 1)
    assert (s.usage_retention_days, s.stale_alert_interval_s) == (30, 5)


def test_reads_environment_at_call_time(monkeypatch):
    assert load_settings().request_timeout_s == 10
    monkeypatch.setenv("REQUEST_TIMEOUT_S", "2")
    assert load_settings().request_timeout_s == 2

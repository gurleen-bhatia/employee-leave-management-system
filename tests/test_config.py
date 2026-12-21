"""Settings come from environment variables."""

import pytest
from pydantic import ValidationError

from app.core.config import Settings, get_settings

_SETTING_NAMES = (
    "DATABASE_URL",
    "APP_ENV",
    "LOG_LEVEL",
    "CORS_ORIGINS",
    "DB_CONNECT_TIMEOUT_SECONDS",
    "BUILD_SHA",
)


def test_settings_load_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://leave@db:5432/leave")
    monkeypatch.setenv("APP_ENV", "dev")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("CORS_ORIGINS", "http://a.example, http://b.example,")
    monkeypatch.setenv("DB_CONNECT_TIMEOUT_SECONDS", "5")
    monkeypatch.setenv("BUILD_SHA", "abc123")

    settings = get_settings()

    assert settings.database_url == "postgresql+psycopg://leave@db:5432/leave"
    assert settings.app_env == "dev"
    assert settings.log_level == "DEBUG"
    assert settings.cors_origin_list == ["http://a.example", "http://b.example"]
    assert settings.db_connect_timeout_seconds == 5
    assert settings.build_sha == "abc123"


def test_settings_have_local_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in _SETTING_NAMES:
        monkeypatch.delenv(name, raising=False)

    settings = Settings()

    assert settings.database_url.startswith("postgresql+psycopg://")
    assert settings.app_env == "local"
    assert settings.log_level == "INFO"
    assert settings.cors_origin_list == ["http://localhost:5173"]
    assert settings.db_connect_timeout_seconds == 3


def test_get_settings_is_cached() -> None:
    assert get_settings() is get_settings()


def test_settings_reject_an_unknown_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "staging")

    with pytest.raises(ValidationError):
        Settings()

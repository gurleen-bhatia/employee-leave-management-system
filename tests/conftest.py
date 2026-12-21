"""Shared fixtures: fresh settings and engine per test, SQLite databases, clean logging."""

import logging
from collections.abc import Iterator
from pathlib import Path

import pytest

from app.core.config import get_settings
from app.core.logging import HANDLER_NAME
from app.db.session import get_engine, get_sessionmaker


def _clear_caches() -> None:
    if get_engine.cache_info().currsize:
        get_engine().dispose()
    get_sessionmaker.cache_clear()
    get_engine.cache_clear()
    get_settings.cache_clear()


@pytest.fixture(autouse=True)
def fresh_settings() -> Iterator[None]:
    """Each test reads settings and builds its engine from its own environment."""
    _clear_caches()
    yield
    _clear_caches()


@pytest.fixture(autouse=True)
def restore_root_logger() -> Iterator[None]:
    """Remove the JSON handler configure_logging installs and restore the root level."""
    root = logging.getLogger()
    level = root.level
    yield
    for handler in [h for h in root.handlers if h.get_name() == HANDLER_NAME]:
        root.removeHandler(handler)
    root.setLevel(level)


@pytest.fixture
def database_url(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    """DATABASE_URL pointing at a new, empty SQLite database file."""
    path = tmp_path / "app.db"
    url = f"sqlite:///{path.as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    return url


@pytest.fixture
def unreachable_database_url(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    """DATABASE_URL that cannot be opened, because its directory does not exist."""
    path = tmp_path / "missing" / "app.db"
    url = f"sqlite:///{path.as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    return url

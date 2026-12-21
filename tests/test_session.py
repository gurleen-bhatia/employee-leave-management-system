"""Engine and session setup."""

import pytest
from sqlalchemy import text

from app.core.config import Settings
from app.db.session import engine_options, get_engine, get_session, get_sessionmaker


def test_engine_options_set_a_connect_timeout_for_postgresql() -> None:
    settings = Settings(
        database_url="postgresql+psycopg://leave@db.invalid:5432/leave",
        db_connect_timeout_seconds=2,
    )

    options = engine_options(settings)

    assert options["pool_pre_ping"] is True
    assert options["connect_args"] == {"connect_timeout": 2}


def test_engine_options_add_no_connect_args_for_sqlite() -> None:
    options = engine_options(Settings(database_url="sqlite://"))

    assert options["pool_pre_ping"] is True
    assert options["connect_args"] == {}


@pytest.mark.usefixtures("database_url")
def test_get_engine_is_cached_and_reads_database_url() -> None:
    engine = get_engine()

    assert engine is get_engine()
    assert engine.dialect.name == "sqlite"


@pytest.mark.usefixtures("database_url")
def test_get_session_yields_a_working_session() -> None:
    sessions = get_session()
    session = next(sessions)

    assert session.execute(text("SELECT 1")).scalar_one() == 1
    assert get_sessionmaker() is get_sessionmaker()
    sessions.close()

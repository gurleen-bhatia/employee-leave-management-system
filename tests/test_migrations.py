"""Alembic migrations on an empty database (AC-6)."""

import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text

from app.main import create_app

ROOT = Path(__file__).resolve().parents[1]
POSTGRES_URL = os.environ.get("TEST_POSTGRES_URL")
COUNT_ROWS = text("SELECT COUNT(*) FROM app_metadata")
CURRENT_VERSION = text("SELECT version_num FROM alembic_version")


def alembic_config() -> Config:
    config = Config(str(ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(ROOT / "migrations"))
    return config


def assert_initial_schema(url: str) -> None:
    engine = create_engine(url)
    try:
        inspector = inspect(engine)
        assert "app_metadata" in inspector.get_table_names()
        columns = {column["name"] for column in inspector.get_columns("app_metadata")}
        assert columns == {"id", "schema_version", "created_at"}
        with engine.connect() as connection:
            assert connection.execute(COUNT_ROWS).scalar_one() == 0
            assert connection.execute(CURRENT_VERSION).scalar_one() == "0001"
    finally:
        engine.dispose()


def test_upgrade_head_creates_the_schema_on_an_empty_database(database_url: str) -> None:
    command.upgrade(alembic_config(), "head")

    assert_initial_schema(database_url)


@pytest.mark.usefixtures("database_url")
def test_app_starts_with_no_data_after_migrating() -> None:
    command.upgrade(alembic_config(), "head")

    with TestClient(create_app()) as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "up"}


def test_downgrade_base_removes_the_schema(database_url: str) -> None:
    config = alembic_config()
    command.upgrade(config, "head")
    command.downgrade(config, "base")

    engine = create_engine(database_url)
    try:
        assert "app_metadata" not in inspect(engine).get_table_names()
    finally:
        engine.dispose()


@pytest.mark.skipif(
    POSTGRES_URL is None,
    reason="TEST_POSTGRES_URL is not set; the SQLite tests above cover an empty database",
)
def test_upgrade_head_on_an_empty_postgresql_database(monkeypatch: pytest.MonkeyPatch) -> None:
    assert POSTGRES_URL is not None
    monkeypatch.setenv("DATABASE_URL", POSTGRES_URL)
    config = alembic_config()
    command.upgrade(config, "head")
    try:
        assert_initial_schema(POSTGRES_URL)
    finally:
        command.downgrade(config, "base")

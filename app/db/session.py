"""Database engine and sessions."""

from collections.abc import Generator
from functools import lru_cache
from typing import Any

from sqlalchemy import Engine, create_engine, make_url
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings, get_settings


def engine_options(settings: Settings) -> dict[str, Any]:
    """Keyword arguments for create_engine.

    pool_pre_ping discards connections the database has dropped. For PostgreSQL, a short
    connect timeout makes an unreachable database fail fast instead of hanging.
    """
    connect_args: dict[str, Any] = {}
    if make_url(settings.database_url).get_backend_name() == "postgresql":
        connect_args["connect_timeout"] = settings.db_connect_timeout_seconds
    return {"pool_pre_ping": True, "connect_args": connect_args}


@lru_cache
def get_engine() -> Engine:
    """The process-wide engine, built from DATABASE_URL."""
    settings = get_settings()
    return create_engine(settings.database_url, **engine_options(settings))


@lru_cache
def get_sessionmaker() -> sessionmaker[Session]:
    """Session factory bound to the process-wide engine."""
    return sessionmaker(bind=get_engine(), autoflush=False, expire_on_commit=False)


def get_session() -> Generator[Session, None, None]:
    """FastAPI dependency: one session per request, always closed."""
    session = get_sessionmaker()()
    try:
        yield session
    finally:
        session.close()

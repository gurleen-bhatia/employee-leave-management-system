"""GET /api/health: 200 when the database answers, 503 when it cannot be reached."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from app.db.session import get_engine
from app.main import create_app


@pytest.mark.usefixtures("database_url")
def test_health_returns_200_when_database_is_up() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "up"}


@pytest.mark.usefixtures("unreachable_database_url")
def test_health_returns_503_when_database_is_unreachable() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/api/health")

    assert response.status_code == 503
    assert response.json() == {"status": "degraded", "database": "down"}


def test_health_with_overridden_engine_does_not_leak_the_error(tmp_path: Path) -> None:
    missing = tmp_path / "missing" / "app.db"
    broken = create_engine(f"sqlite:///{missing.as_posix()}")
    app = create_app()
    app.dependency_overrides[get_engine] = lambda: broken
    try:
        with TestClient(app) as client:
            response = client.get("/api/health")
    finally:
        broken.dispose()

    assert response.status_code == 503
    assert response.json() == {"status": "degraded", "database": "down"}
    assert "unable to open" not in response.text

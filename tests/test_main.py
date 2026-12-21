"""The application factory."""

import logging

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app


def test_create_app_registers_the_health_router_under_api() -> None:
    app = create_app()

    assert app.url_path_for("health") == "/api/health"
    assert "/api/health" in app.openapi()["paths"]


def test_create_app_applies_the_given_settings() -> None:
    settings = Settings(cors_origins="http://localhost:5173", log_level="WARNING")

    app = create_app(settings)
    with TestClient(app) as client:
        response = client.options(
            "/api/health",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "GET",
            },
        )

    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert logging.getLogger().level == logging.WARNING

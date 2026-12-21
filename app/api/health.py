"""Health endpoint: reports whether the API and its database are up."""

import logging
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel
from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError

from app.db.session import get_engine

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


class HealthStatus(BaseModel):
    """Health of the API and its database."""

    status: Literal["ok", "degraded"]
    database: Literal["up", "down"]


@router.get(
    "/health",
    response_model=HealthStatus,
    responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"model": HealthStatus}},
)
def health(response: Response, engine: Annotated[Engine, Depends(get_engine)]) -> HealthStatus:
    """200 when the database answers ``SELECT 1``; 503 with database "down" otherwise.

    The error itself is never returned to the caller; only its type is logged.
    """
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        logger.warning("database health check failed", extra={"error_type": type(exc).__name__})
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return HealthStatus(status="degraded", database="down")
    return HealthStatus(status="ok", database="up")

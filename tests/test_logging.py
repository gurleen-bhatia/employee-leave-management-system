"""Structured JSON logging."""

import io
import json
import logging
from collections.abc import Iterator
from datetime import datetime

import pytest

from app.core.logging import HANDLER_NAME, JsonFormatter, configure_logging

LOGGER_NAME = "tests.json_formatter"


@pytest.fixture
def captured() -> Iterator[tuple[logging.Logger, io.StringIO]]:
    """A logger whose only handler writes JSON lines into a string buffer."""
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    logger = logging.getLogger(LOGGER_NAME)
    logger.handlers.clear()
    logger.addHandler(handler)
    logger.propagate = False
    logger.setLevel(logging.DEBUG)
    yield logger, stream
    logger.removeHandler(handler)


def test_json_formatter_writes_the_expected_fields(
    captured: tuple[logging.Logger, io.StringIO],
) -> None:
    logger, stream = captured

    logger.warning("leave %s approved", "request-1", extra={"request_id": "abc"})

    record = json.loads(stream.getvalue())
    assert record["level"] == "WARNING"
    assert record["logger"] == LOGGER_NAME
    assert record["message"] == "leave request-1 approved"
    assert record["request_id"] == "abc"
    assert datetime.fromisoformat(record["timestamp"]).tzinfo is not None
    assert "exception" not in record
    assert "args" not in record
    assert "msg" not in record


def test_json_formatter_includes_the_exception(
    captured: tuple[logging.Logger, io.StringIO],
) -> None:
    logger, stream = captured

    try:
        raise ValueError("boom")
    except ValueError:
        logger.exception("failed")

    record = json.loads(stream.getvalue())
    assert record["level"] == "ERROR"
    assert "ValueError: boom" in record["exception"]


def test_json_formatter_serialises_unknown_types_as_text(
    captured: tuple[logging.Logger, io.StringIO],
) -> None:
    logger, stream = captured

    logger.info("path", extra={"where": io})

    record = json.loads(stream.getvalue())
    assert "module 'io'" in record["where"]


def test_configure_logging_installs_one_json_handler_on_the_root_logger() -> None:
    configure_logging("debug")
    configure_logging("DEBUG")

    root = logging.getLogger()
    ours = [h for h in root.handlers if h.get_name() == HANDLER_NAME]
    assert len(ours) == 1
    assert isinstance(ours[0].formatter, JsonFormatter)
    assert root.level == logging.DEBUG
    uvicorn_access = logging.getLogger("uvicorn.access")
    assert uvicorn_access.handlers == []
    assert uvicorn_access.propagate is True

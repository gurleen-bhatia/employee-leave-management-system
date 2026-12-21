"""Structured JSON logging to standard output."""

import json
import logging
import sys
from datetime import UTC, datetime
from typing import Any

HANDLER_NAME = "app-json-stdout"

_RECORD_ATTRIBUTES = set(vars(logging.LogRecord("", logging.INFO, "", 0, "", None, None)))
_STANDARD_ATTRIBUTES = frozenset(_RECORD_ATTRIBUTES | {"message", "asctime", "color_message"})


class JsonFormatter(logging.Formatter):
    """Formats each record as one JSON object per line.

    Fields passed with ``extra=`` are added to the object.
    """

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key, value in vars(record).items():
            if key not in _STANDARD_ATTRIBUTES and not key.startswith("_"):
                payload[key] = value
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


def configure_logging(level: str) -> None:
    """Send every log record, including uvicorn's and alembic's, to stdout as JSON.

    Calling it again replaces the handler it installed instead of adding another.
    """
    root = logging.getLogger()
    for existing in [h for h in root.handlers if h.get_name() == HANDLER_NAME]:
        root.removeHandler(existing)
    handler = logging.StreamHandler(sys.stdout)
    handler.set_name(HANDLER_NAME)
    handler.setFormatter(JsonFormatter())
    root.addHandler(handler)
    root.setLevel(level.upper())
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access", "alembic"):
        named = logging.getLogger(name)
        named.handlers.clear()
        named.propagate = True

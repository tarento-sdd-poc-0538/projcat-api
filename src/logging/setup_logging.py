"""Loguru configuration: JSON in production, text locally."""

import json
import logging
import sys
from datetime import UTC, datetime
from typing import Any

from loguru import logger

from src.configs.app_settings import AppSettings, LogFormatType

_LOG = logger

_CORRELATION_DEFAULT = "-"


def get_logger() -> Any:
    """Return the shared loguru logger."""
    return _LOG


def _json_sink(message: Any) -> None:
    record = message.record
    extra: dict[str, Any] = dict(record["extra"])
    payload: dict[str, Any] = {
        "timestamp": datetime.fromtimestamp(record["time"].timestamp(), tz=UTC).isoformat(),
        "level": record["level"].name,
        "message": record["message"],
        "service": extra.pop("service", ""),
        "environment": extra.pop("environment", ""),
        "correlation_id": extra.pop("correlation_id", _CORRELATION_DEFAULT),
    }
    payload.update(extra)
    sys.stderr.write(json.dumps(payload, default=str) + "\n")


def setup_logging(settings: AppSettings) -> None:
    """Configure loguru sinks and the stdlib root level from settings."""
    _LOG.remove()
    _LOG.configure(
        extra={
            "service": settings.service_name,
            "environment": settings.environment,
            "correlation_id": _CORRELATION_DEFAULT,
        }
    )
    if settings.log_format is LogFormatType.JSON:
        _LOG.add(_json_sink, level=settings.log_level)
    else:
        _LOG.add(
            sys.stderr,
            level=settings.log_level,
            format=(
                "{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | "
                "{extra[correlation_id]} | {message} | {extra}"
            ),
        )
    root = logging.getLogger()
    root.setLevel(settings.log_level)
    root.handlers.clear()

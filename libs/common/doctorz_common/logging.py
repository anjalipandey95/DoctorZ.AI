from collections.abc import MutableMapping
import logging
from typing import Any
import structlog
from .context import request_ctx

PHI_KEYS = {
    "content", "message_text", "text", "password", "token", "access_token",
    "authorization", "phone", "email", "name", "full_name", "aadhaar",
    "address", "date_of_birth", "file_content",
}


def _redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: "[REDACTED]" if k.lower() in PHI_KEYS else _redact(v) for k, v in value.items()}
    return value


def drop_phi(_: Any, __: str, event_dict: MutableMapping[str, Any]) -> MutableMapping[str, Any]:
    return {k: ("[REDACTED]" if k.lower() in PHI_KEYS else _redact(v)) for k, v in event_dict.items()}


def _add_request_context(_: Any, __: str, event_dict: MutableMapping[str, Any]) -> MutableMapping[str, Any]:
    ctx = request_ctx.get()
    if ctx is not None:
        event_dict.setdefault("request_id", ctx.request_id)
        event_dict.setdefault("user_id", ctx.user_id)
        event_dict.setdefault("org_id", ctx.org_id)
    return event_dict


def configure_logging(service: str, level: str = "INFO", json: bool = True) -> None:
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            lambda _l, _m, ed: {**ed, "service": service},
            _add_request_context,
            drop_phi,
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer() if json else structlog.dev.ConsoleRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            logging.getLevelNamesMapping()[level.upper()]
        ),
        cache_logger_on_first_use=True,
    )


get_logger = structlog.get_logger
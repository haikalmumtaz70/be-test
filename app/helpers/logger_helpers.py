from __future__ import annotations

import inspect
import logging
import os
import sys
from typing import Any, Dict, Final

import orjson
from flask import g, has_request_context, request

RESERVED_ATTRS: Final[set[str]] = {
    *(
        name
        for name, _ in logging.LogRecord("", 0, "", 0, "", (), None).__dict__.items()
    ),
    "message",
    "exc_info",
    "exc_text",
    "stack_info",
}

DEFAULT_REQUEST_KEYS: Final[tuple] = (
    (
        "request_id",
        lambda: g.get("request_id") or request.headers.get("X-Request-ID", "-"),
    ),
    ("method", lambda: request.method),
)


def _get_caller_info() -> Dict[str, str]:
    """Mendapatkan info class, function, file dari pemanggil asli log."""
    try:
        frame = inspect.currentframe()
        if not frame or not frame.f_back or not frame.f_back.f_back:
            return {"class": "", "function": "", "file": ""}
        
        caller_frame = frame.f_back.f_back
        while caller_frame:
            info = inspect.getframeinfo(caller_frame)
            module = inspect.getmodule(caller_frame)
            if not module:
                next_frame = caller_frame.f_back
                if next_frame is None:
                    break
                caller_frame = next_frame
                continue
                
            module_name = module.__name__
            class_name = None
            locals_dict = caller_frame.f_locals

            if "self" in locals_dict:
                class_name = locals_dict["self"].__class__.__name__

            if class_name != "ORJSONFormatter" and module_name != "logging":
                return {
                    "class": class_name or "",
                    "function": info.function,
                    "file": os.path.relpath(info.filename),
                }

            next_frame = caller_frame.f_back
            if next_frame is None:
                break
            caller_frame = next_frame

        return {"class": "", "function": "", "file": ""}
    except Exception:
        return {"class": "", "function": "", "file": ""}


class ORJSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return orjson.dumps(
            _build_log_dict(record),
            option=orjson.OPT_NON_STR_KEYS | orjson.OPT_SORT_KEYS,
        ).decode()


def _build_log_dict(record: logging.LogRecord) -> Dict[str, Any]:
    log = {
        "level": record.levelname,
        "logger": record.name,
        "message": record.getMessage(),
        "module": record.module,
        "lineno": record.lineno,
    }

    caller = _get_caller_info()
    log.update(caller)

    log.update({k: v for k, v in record.__dict__.items() if k not in RESERVED_ATTRS})

    if has_request_context():
        log.update({k: getter() for k, getter in DEFAULT_REQUEST_KEYS})

    return log


def init_json_logger(name: str = "app", level: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.hasHandlers():
        return logger

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(ORJSONFormatter())
    logger.addHandler(handler)
    logger.setLevel(level)
    logger.propagate = False
    return logger


json_logger = init_json_logger("app")
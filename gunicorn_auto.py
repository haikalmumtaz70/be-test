#!/usr/bin/env python3
"""
Auto-tune Gunicorn based on cgroup memory limit – Cloud Run friendly.

Logs via stderr agar muncul di Cloud Logging.
"""

import logging
import os
import sys
from pathlib import Path
from typing import List

# Import json_logger after basic logging setup
logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("gunicorn_auto")

# Add json_logger import
try:
    from app.shared.helpers.logger_helpers import json_logger

    USE_JSON_LOGGER = True
except ImportError:
    USE_JSON_LOGGER = False
    json_logger = logger


def read_cgroup_file(path: str) -> int:
    """Read integer from cgroup file; return 0 if missing."""
    try:
        return int(Path(path).read_text().strip())
    except (FileNotFoundError, ValueError):
        return 0


def get_memory_limit_mb() -> int:
    """Return memory limit in MB (Docker / cgroup)."""
    for path in (
        "/sys/fs/cgroup/memory.max",  # cgroup v2
        "/sys/fs/cgroup/memory/memory.limit_in_bytes",  # cgroup v1
    ):
        limit_bytes = read_cgroup_file(path)
        if limit_bytes > 0:
            return limit_bytes // 1024 // 1024
    return 256  # fallback


memory_mb = get_memory_limit_mb()
workers = max(1, min(memory_mb // 256, 4))
worker_connections = max(10, memory_mb * 10)

# Log with both standard and JSON logger
logger.info(
    "[gunicorn_auto] RAM=%d MB → workers=%d conn=%d",
    memory_mb,
    workers,
    worker_connections,
)

if USE_JSON_LOGGER:
    json_logger.info(
        "Gunicorn auto-tuning configuration",
        extra={
            "memory_mb": memory_mb,
            "workers": workers,
            "worker_connections": worker_connections,
            "port": os.getenv("PORT", "8080"),
            "worker_class": "gevent",
            "timeout": 120,
            "keep_alive": 5,
        },
    )

cmd: List[str] = [
    "gunicorn",
    "run:app",
    "--bind",
    f"0.0.0.0:{os.getenv('PORT', '8080')}",
    "--workers",
    str(workers),
    "--worker-class",
    "gevent",
    "--worker-connections",
    str(worker_connections),
    "--timeout",
    "120",
    "--keep-alive",
    "5",
] + sys.argv[1:]

if USE_JSON_LOGGER:
    json_logger.info(
        "Starting Gunicorn server",
        extra={
            "command": " ".join(cmd),
            "memory_mb": memory_mb,
            "workers": workers,
            "worker_connections": worker_connections,
        },
    )

os.execvp(cmd[0], cmd)

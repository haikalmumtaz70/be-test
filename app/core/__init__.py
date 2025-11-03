"""
Shared core module untuk konfigurasi dan ekstensi Flask.

Modul ini menyediakan:
- Konfigurasi terpusat berdasarkan environment variables
- Inisialisasi ekstensi Flask (SQLAlchemy, Migrate, drivers)
"""

from .config import Config, DevelopmentConfig, ProductionConfig, TestingConfig, config
from .extensions import (
    bigquery_driver,
    db,
    init_extensions,
    migrate,
    postgres_driver_async,
    postgres_driver_sync,
    redis_driver,
)

__all__ = [
    # Config
    "config",
    "Config",
    "DevelopmentConfig",
    "ProductionConfig",
    "TestingConfig",
    # Extensions
    "init_extensions",
    "db",
    "migrate",
    "postgres_driver_sync",
    "postgres_driver_async",
    "redis_driver",
    "bigquery_driver",
]

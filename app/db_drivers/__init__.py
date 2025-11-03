"""
Database drivers untuk aplikasi Flask.

Fitur:
- PostgreSQL driver (sync & async) dengan connection pooling
- Redis driver async dengan JSON serialization
- BigQuery driver async untuk data warehouse
- Singleton pattern untuk efisiensi koneksi

Cara Penggunaan:
    from app.shared.db_drivers import (
        postgres_sync,
        postgres_async,
        redis_async,
        bigquery_async,
    )
"""

from .bigquery import bigquery_driver
from .postgres import (
    postgres_driver_async,
    postgres_driver_sync,
)
from .redis import redis_driver_async as redis_driver
from .redis_sync import redis_driver_sync

__all__ = [
    # PostgreSQL drivers
    "postgres_driver_async",
    "postgres_driver_sync",
    # Redis drivers
    "redis_driver",
    "redis_driver_sync",
    # BigQuery driver
    "bigquery_driver",
]

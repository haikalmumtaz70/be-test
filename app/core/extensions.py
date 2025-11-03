"""
Extension initializer for Flask.

- Registers SQLAlchemy + Migrate for migrations only.
- Initializes all external drivers (Postgres, Redis, BigQuery).
- Keeps SQLAlchemy lightweight (only for migrations).
"""

from app.db_drivers import (
    bigquery_driver,
    postgres_driver_async,
    postgres_driver_sync,
    redis_driver,
)
from app.db_drivers.redis_sync import redis_driver_sync
from app.models.base import Base
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

# SQLAlchemy instance used **only** for migrations
db = SQLAlchemy(model_class=Base)
migrate = Migrate()


def init_extensions(app) -> None:
    """
    Initialize Flask extensions and drivers.

    Steps:
    1. Bind SQLAlchemy & Migrate for schema migrations.
    2. Configure Postgres, Redis, and BigQuery drivers.
    """
    db.init_app(app)
    migrate.init_app(app, db)

    postgres_driver_async.init_app(app)
    postgres_driver_sync.init_app(app)
    redis_driver.init_app(app)
    redis_driver_sync.init_app(app)
    bigquery_driver.init_app(app)

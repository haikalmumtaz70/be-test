"""
Centralized 12-factor configuration.

Usage:
    from app.shared.core import Config
    current = config[os.getenv("FLASK_ENV", "default")]
    print(current.DATABASE_URL)
"""

from __future__ import annotations

import os

from dotenv import load_dotenv
from datetime import timedelta

load_dotenv()


class Config:
    """
    Base configuration class.

    Semua nilai diambil dari environment variable dengan default yang aman
    untuk development/testing. Tidak ada nilai hard-coded sensitif.
    """
    MICROSERVICE_NAME = os.getenv("MICROSERVICE_NAME")

    # Flask
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")

    # Database
    DATABASE_URL = os.getenv("DATABASE_URL")
    POOL_MIN = int(os.getenv("POOL_MIN", "1"))
    POOL_MAX = int(os.getenv("POOL_MAX", "10"))

    # Redis
    REDIS_URL = os.getenv("REDIS_URL")
    REDIS_USER_CACHE_TTL = int(os.getenv("REDIS_USER_CACHE_TTL", "3600"))
    REDIS_PRODUCT_TTL = int(os.getenv("REDIS_PRODUCT_TTL", "3600"))
    REDIS_CATEGORY_TTL = int(os.getenv("REDIS_CATEGORY_TTL", "3600"))
    REDIS_ALL_CATEGORIES_TTL = int(os.getenv("REDIS_ALL_CATEGORIES_TTL", "3600"))

    # BigQuery
    BIGQUERY_PROJECT_ID = os.getenv("BIGQUERY_PROJECT_ID", "")
    BIGQUERY_CREDENTIALS_PATH = os.getenv("BIGQUERY_CREDENTIALS_PATH", "")

    # JWT & security
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    ACCESS_EXP_MIN = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", "15"))
    REFRESH_EXP_DAYS = int(os.getenv("JWT_REFRESH_TOKEN_EXPIRES", "30"))
    ISSUER = os.getenv("ISSUER", "flask-api")
    AUDIENCE = os.getenv("AUDIENCE", "flask-api")
    REFRESH_COOKIE_NAME = os.getenv("REFRESH_COOKIE_NAME", "refresh_token")
    REFRESH_COOKIE_DAYS = int(os.getenv("REFRESH_COOKIE_DAYS", "30"))
    
    JWT_SECRET_KEY = SECRET_KEY  # wajib
    JWT_ACCESS_TOKEN_EXPIRES = ACCESS_EXP_MIN * 60  # detik
    JWT_REFRESH_TOKEN_EXPIRES = REFRESH_EXP_DAYS * 24 * 60 * 60  # detik

    # App security
    MAX_CONTENT_MB = int(os.getenv("MAX_CONTENT_MB", "1"))
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    # Server
    PORT = int(os.getenv("PORT", "5001"))
    
    BASE_URL_MASTER = os.environ.get("BASE_URL_MASTER")
    
    INTERNAL_API_KEY = os.getenv("INTERNAL_API_KEY")  # 32+ karakter random
    EXTERNAL_API_KEY = os.getenv("EXTERNAL_API_KEY")  # 32+ karakter random
    SIGNATURE_SECRET = os.getenv("SIGNATURE_SECRET") 


class DevelopmentConfig(Config):
    """Konfigurasi untuk development."""

    DEBUG = True


class ProductionConfig(Config):
    """Konfigurasi untuk production."""

    DEBUG = False


class TestingConfig(Config):
    """Konfigurasi untuk unit / integration test."""

    TESTING = True
    DATABASE_URL = os.getenv(
        "TEST_DATABASE_URL", "postgresql://user:pass@localhost/test_db"
    )


# Factory mapping untuk dipilih berdasarkan FLASK_ENV
config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}

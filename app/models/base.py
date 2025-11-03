"""
SQLAlchemy Base + Timestamp mixin.

Fitur:
- Base class untuk semua model SQLAlchemy
- TimestampMixin untuk kolom created_at dan updated_at otomatis
- UTC timezone untuk konsistensi waktu
- Auto-update untuk kolom updated_at

Cara Penggunaan:
    from app.shared.models.base import Base, TimestampMixin

    class User(Base, TimestampMixin):
        __tablename__ = "users"
        id = Column(Integer, primary_key=True)
        ...
"""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class TimestampMixin:
    """
    Mixin untuk menambahkan kolom `created_at` dan `updated_at`.

    Fitur:
    - `created_at` : diisi otomatis saat INSERT (UTC)
    - `updated_at` : diisi otomatis saat INSERT & UPDATE (UTC)
    - Menggunakan UTC timezone untuk konsistensi
    """

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

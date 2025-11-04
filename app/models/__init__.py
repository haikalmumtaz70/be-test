"""
Base models dan mixins untuk SQLAlchemy.

Fitur:
- Base model dengan konfigurasi SQLAlchemy
- Timestamp mixin untuk created_at dan updated_at
- Konfigurasi yang konsisten untuk semua model

Cara Penggunaan:
    from app.shared.models import Base, TimestampMixin

    class User(Base, TimestampMixin):
        __tablename__ = "users"
        # ... model fields
"""

import importlib

from .base import Base, TimestampMixin


importlib.import_module("app.models.models")


__all__ = [
    "Base",
    "TimestampMixin",
    'PaymentChannel',
    'SellingItem',
    'Status',
    'Tax',
    'WarehouseSetting',
    
]

"""
Middleware untuk aplikasi Flask.

Fitur:
- Error handlers global dengan logging JSON
- Security middleware untuk JWT validation
- Request ID tracking otomatis
- Security headers injection

Cara Penggunaan:
    from app.shared.middleware import (
        register_error_handlers,
        secure,
        AppError,
        NotFoundError,
    )
"""

from .error_handler import (
    AppError,
    AuthenticationError,
    CacheError,
    ConflictError,
    DatabaseError,
    NotFoundError,
    register_error_handlers,
)
from .error_handler import ValidationError400 as ValidationError
from .security import secure

__all__ = [
    # Error handling
    "register_error_handlers",
    "AppError",
    "CacheError",
    "DatabaseError",
    "ValidationError",
    "NotFoundError",
    "ConflictError",
    "AuthenticationError",
    # Security middleware
    "secure",
]

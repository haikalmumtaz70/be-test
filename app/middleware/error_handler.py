"""
Global error handlers for Flask.

How to use:
    from app.shared.middleware.error_handler import (
        register_error_handlers,
        NotFoundError,
        ValidationError400,
    )

    register_error_handlers(app)

    @bp.route("/users/<int:user_id>")
    def get_user(user_id: int):
        if not user:
            raise NotFoundError("User not found")
"""

from __future__ import annotations

from typing import Tuple

from flask import Flask, Response, jsonify
from pydantic import ValidationError

from app.helpers.logger_helpers import json_logger


class AppError(Exception):
    """
    Base exception untuk semua kesalahan bisnis.

    Attributes:
        message     : Pesan untuk client.
        status_code : HTTP status code.
    """

    def __init__(self, message: str, status_code: int = 500) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


# ---------- Domain-specific exceptions ----------
class ValidationError400(AppError):
    """Kesalahan validasi (400 Bad Request)."""

    def __init__(self, message: str) -> None:
        super().__init__(message, 400)


class AuthenticationError(AppError):
    """Kesalahan autentikasi (401 Unauthorized)."""

    def __init__(self, message: str = "Authentication required") -> None:
        super().__init__(message, 401)


class AuthorizationError(AppError):
    """Kesalahan otorisasi (403 Forbidden)."""

    def __init__(self, message: str = "Access denied") -> None:
        super().__init__(message, 403)


class NotFoundError(AppError):
    """Resource tidak ditemukan (404 Not Found)."""

    def __init__(self, message: str = "Resource not found") -> None:
        super().__init__(message, 404)


class ConflictError(AppError):
    """Konflik data (409 Conflict)."""

    def __init__(self, message: str = "Resource conflict") -> None:
        super().__init__(message, 409)


class DatabaseError(AppError):
    """Kesalahan database (500 Internal Server Error)."""

    def __init__(self, message: str = "Database error") -> None:
        super().__init__(message, 500)


class CacheError(AppError):
    """Kesalahan cache (500 Internal Server Error)."""

    def __init__(self, message: str = "Cache error") -> None:
        super().__init__(message, 500)


def register_error_handlers(app: Flask) -> None:
    """
    Daftarkan semua handler ke Flask.

    Dipanggil sekali saat bootstrap aplikasi:

        register_error_handlers(app)

    Handler yang didaftarkan:
        - AppError & subclass
        - Pydantic ValidationError → 400
        - 404, 405, 500, dan Exception tak terduga
    """

    # Custom business exceptions
    @app.errorhandler(AppError)
    def handle_app_error(err: AppError) -> Tuple[Response, int]:
        json_logger.error("AppError: %s", err.message)
        return jsonify(status="error", message=err.message), err.status_code

    # Pydantic validation errors
    @app.errorhandler(ValidationError)
    def handle_pydantic_error(err: ValidationError) -> Tuple[Response, int]:
        errors = err.errors()
        if errors:
            error = errors[0]
            field = error.get("loc", ["field"])[-1]
            msg = error.get("msg", "Validation error")
            
            # Clean up common validation messages
            if "Value error" in msg:
                msg = msg.replace("Value error, ", "")
            elif "type=value_error" in str(error):
                msg = error.get("ctx", {}).get("reason", msg)
            
            error_msg = msg if field == "field" else f"{field}: {msg}"
        else:
            error_msg = "Data tidak valid"
        
        json_logger.warning("ValidationError: %s", error_msg)
        return jsonify(status="fail", message=error_msg), 400

    # HTTP errors
    @app.errorhandler(404)
    def handle_not_found(_) -> Tuple[Response, int]:
        return jsonify(status="error", message="Endpoint not found"), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(_) -> Tuple[Response, int]:
        return jsonify(status="error", message="Method not allowed"), 405

    @app.errorhandler(500)
    def handle_internal(_) -> Tuple[Response, int]:
        json_logger.exception("Internal server error")
        return jsonify(status="error", message="Internal server error"), 500

    # Catch-all for unexpected exceptions
    @app.errorhandler(Exception)
    def handle_unexpected(err: Exception) -> Tuple[Response, int]:
        json_logger.exception("Unexpected error: %s", err)
        return jsonify(status="error", message="An unexpected error occurred"), 500

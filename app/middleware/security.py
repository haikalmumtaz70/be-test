"""
Decorator keamanan dan utilitas helper untuk endpoint Flask.

Fitur:
- Validasi JWT token otomatis
- Inject user_id ke Flask g context
- Header keamanan otomatis (HSTS, X-Frame-Options, dll)
- Validasi ukuran payload untuk mencegah DoS
- Request ID tracking untuk debugging

Cara Penggunaan:
    from app.shared.middleware.security import secure

    @bp.route("/profile")
    @secure(require_auth=True)        # token wajib
    def profile():
        return BaseResponse.success({"user": g.user_id})

    @bp.route("/public")
    @secure(require_auth=False)       # tanpa token
    def public():
        return BaseResponse.success({"hello": "world"})
"""

from __future__ import annotations

from functools import wraps
from typing import Tuple
from uuid import uuid4

import jwt
from app.helpers.logger_helpers import json_logger
from app.helpers.response_helpers import BaseResponse
from flask import Response, current_app, g, request
from app.helpers.jwt_helpers import JWTTokenManager


# ---------- Private Helpers ----------
def _extract_token() -> str | None:
    """Mengambil Bearer token dari header Authorization."""
    auth = request.headers.get("Authorization", "")
    return auth.split(" ", 1)[1] if auth.startswith("Bearer ") else None


def _validate_token(token: str) -> dict:
    """
    Memvalidasi JWT access-token.

    Returns:
        payload dict jika valid.

    Raises:
        ValueError bila token invalid / expired.
    """
    cfg = current_app.config
    try:
        payload = jwt.decode(
            token,
            cfg["SECRET_KEY"],
            algorithms=[cfg["ALGORITHM"]],
            issuer=cfg["ISSUER"],
            audience=cfg["AUDIENCE"],
        )
        if payload.get("type") != "access":
            raise ValueError("Token type mismatch")
        return payload
    except jwt.ExpiredSignatureError:
        raise ValueError("Token has expired")
    except jwt.InvalidTokenError as e:
        raise ValueError(f"Invalid token: {e}")


def _inject_security_headers(resp: Response) -> None:
    """Menambahkan header keamanan pada response."""
    resp.headers.update(
        {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
            "X-Request-ID": g.request_id,
        }
    )


def _normalize_response(obj) -> Tuple[Response, int]:
    """Menormalisasi hasil handler menjadi (Response, status_code)."""
    return obj if isinstance(obj, tuple) else (obj, obj.status_code)


# ---------- Decorator ----------
def secure(require_auth: bool = True):
    """
    Decorator untuk proteksi endpoint.

    Fitur:
    - Menyambung `g.user_id` & `g.access_token` jika token valid.
    - Menambahkan header keamanan otomatis.
    - Memastikan ukuran payload tidak melebihi batas.
    - Request ID tracking untuk debugging.

    Args:
        require_auth (bool):
            True  → token wajib (401 jika tidak ada / invalid)
            False → token opsional (g.user_id bisa None)

    Returns:
        Tuple[Response, int] yang sudah di-inject header keamanan.
    """

    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            cfg = current_app.config
            g.request_id = request.headers.get("X-Request-ID", str(uuid4()))

            # --- cek ukuran payload ---
            max_bytes = cfg["MAX_CONTENT_MB"] * 1024 * 1024
            if request.content_length and request.content_length > max_bytes:
                json_logger.warning(
                    "Payload too large",
                    extra={"size": request.content_length, "max": max_bytes},
                )
                return BaseResponse.fail("Payload too large", 413)

            # --- init g ---
            g.user_id = None
            g.business_id = None
            g.ting_id = request.headers.get("X-Ting-ID")
            g.access_token = None

            # --- validasi JWT ---
            if require_auth:
                auth_header = request.headers.get("Authorization", "")
                if not auth_header.startswith("Bearer "):
                    json_logger.warning("Missing or invalid Authorization header")
                    return BaseResponse.fail("Missing token", 401)

                token = auth_header.split(" ", 1)[1]
                g.access_token = token

                try:
                    payload = JWTTokenManager.decode_token(token, verify_type="access")
                    g.user_id = payload.get("sub")

                    # Ambil business_id dari extra / metadata
                    business_id = payload.get("business_id")
                    if not business_id:
                        # jika business_id tidak ada, coba dari metadata dict
                        metadata = payload.get("metadata", {})
                        if metadata:
                            business_id = next(iter(metadata.keys()))
                    g.business_id = business_id

                except ValueError as e:
                    json_logger.warning("Authentication failed", extra={"error": str(e)})
                    return BaseResponse.fail(str(e), 401)

            # --- jalankan handler ---
            result = f(*args, **kwargs)
            response, status = result if isinstance(result, tuple) else (result, result.status_code)

            # --- inject security headers ---
            response.headers.update(
                {
                    "X-Content-Type-Options": "nosniff",
                    "X-Frame-Options": "DENY",
                    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
                    "X-Request-ID": g.request_id,
                }
            )

            return response, status

        return wrapper

    return decorator

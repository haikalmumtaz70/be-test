"""
Utilitas helper JWT untuk Flask.

Fitur:
- Membuat & decode access / refresh tokens
- Menambahkan / menghapus cookie refresh-token
- Semua pengaturan dibaca dari konfigurasi Flask

Import:
    from app.shared.helpers.jwt_helpers import JWTHelper
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional, Tuple

import jwt
from flask import Response, current_app


class JWTHelper:
    """
    Static helper untuk operasi JWT dan cookie refresh-token.
    """

    # ---------- internal ----------
    @staticmethod
    def _get_config() -> Dict[str, Any]:
        """Mengambil konfigurasi dari Flask current_app."""
        return current_app.config

    @staticmethod
    def _build_payload(
        *,
        sub: str,
        type_: str,
        exp_delta: timedelta,
        extra: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Membangun payload JWT standar.

        Args:
            sub        : subject (user_id, string).
            type_      : "access" atau "refresh".
            exp_delta  : durasi token.
            extra      : field tambahan opsional.
        """
        cfg = JWTHelper._get_config()
        now = datetime.now(timezone.utc)
        payload = {
            "iss": cfg["ISSUER"],
            "aud": cfg["AUDIENCE"],
            "iat": now,
            "nbf": now,
            "exp": now + exp_delta,
            "jti": str(uuid.uuid4()),
            "sub": sub,
            "type": type_,
        }
        if extra:
            payload.update(extra)
        return payload

    # ---------- token creation ----------
    @staticmethod
    def create_access_token(
        user_id: int,
        extra: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Membuat access-token.

        Args:
            user_id : id user (int).
            extra   : dict tambahan (opsional).

        Returns:
            JWT string.
        """
        cfg = JWTHelper._get_config()
        payload = JWTHelper._build_payload(
            sub=str(user_id),
            type_="access",
            exp_delta=timedelta(minutes=cfg["ACCESS_EXP_MIN"]),
            extra=extra,
        )
        return jwt.encode(payload, cfg["SECRET_KEY"], algorithm=cfg["ALGORITHM"])

    @staticmethod
    def create_refresh_token(
        user_id: int,
        extra: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Membuat refresh-token.

        Args:
            user_id : id user (int).
            extra   : dict tambahan (opsional).

        Returns:
            JWT string.
        """
        cfg = JWTHelper._get_config()
        payload = JWTHelper._build_payload(
            sub=str(user_id),
            type_="refresh",
            exp_delta=timedelta(days=cfg["REFRESH_EXP_DAYS"]),
            extra=extra,
        )
        return jwt.encode(payload, cfg["SECRET_KEY"], algorithm=cfg["ALGORITHM"])

    # ---------- token decoding ----------
    @staticmethod
    def decode_token(
        token: str,
        *,
        verify_type: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Decode dan memvalidasi JWT.

        Args:
            token      : JWT string.
            verify_type: "access" atau "refresh" untuk validasi tipe.

        Returns:
            Payload dict.

        Raises:
            ValueError untuk semua jenis kesalahan token.
        """
        cfg = JWTHelper._get_config()
        try:
            payload = jwt.decode(
                token,
                cfg["SECRET_KEY"],
                algorithms=[cfg["ALGORITHM"]],
                issuer=cfg["ISSUER"],
                audience=cfg["AUDIENCE"],
            )
            if verify_type and payload.get("type") != verify_type:
                raise jwt.InvalidTokenError("Token type mismatch")
            return payload
        except jwt.PyJWTError as e:
            raise ValueError(str(e)) from e

    # ---------- cookie helpers ----------
    @staticmethod
    def _cookie_attrs(for_delete: bool = False) -> Dict[str, Any]:
        """Konfigurasi cookie refresh-token."""
        cfg = JWTHelper._get_config()
        attrs = {
            "key": cfg["REFRESH_COOKIE_NAME"],
            "httponly": True,
            "secure": True,
            "samesite": "Strict",
            "path": "/api/v1",
        }
        if not for_delete:
            attrs["max_age"] = cfg["REFRESH_COOKIE_DAYS"] * 24 * 60 * 60
        return attrs

    @staticmethod
    def attach_refresh_cookie(
        resp: Tuple[Response, int],
        refresh_token: str,
    ) -> Tuple[Response, int]:
        """
        Menambahkan cookie refresh-token pada response.

        Args:
            resp          : (Response, status_code) dari Flask.
            refresh_token : token string.

        Returns:
            Tuple yang sama dengan cookie ter-attach.
        """
        resp[0].set_cookie(value=refresh_token, **JWTHelper._cookie_attrs())
        return resp

    @staticmethod
    def clear_refresh_cookie(resp: Tuple[Response, int]) -> Tuple[Response, int]:
        """
        Menghapus cookie refresh-token.

        Args:
            resp : (Response, status_code) dari Flask.

        Returns:
            Tuple yang sama dengan cookie ter-delete.
        """
        resp[0].delete_cookie(**JWTHelper._cookie_attrs(for_delete=True))
        return resp

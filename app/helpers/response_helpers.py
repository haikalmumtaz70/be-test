"""
Pembuat respons JSON ringan dan konsisten menggunakan orjson.

Fitur:
- Respons sukses, kegagalan, dan error yang konsisten
- Menggunakan orjson untuk performa tinggi
- Selalu mengembalikan Tuple[Response, int] untuk kompatibilitas Flask
- Header keamanan otomatis

Cara Penggunaan:
    from app.shared.helpers.response_helpers import BaseResponse

    # Sukses
    return BaseResponse.success(data={"id": 1}, message="User created")

    # Kegagalan (kesalahan client-side)
    return BaseResponse.fail("Invalid input", 400)

    # Error (kesalahan server-side)
    return BaseResponse.error("Database unavailable", 503)
"""

from typing import Any, Dict, Optional, Tuple

import orjson
from flask import Response


class BaseResponse:
    """
    Kelas statis untuk membangun respons JSON standar.

    Selalu mengembalikan Tuple[Response, int] agar konsisten
    dengan decorator `secure` dan Flask error handler.
    """

    @staticmethod
    def _make_response(
        body: Dict[str, Any],
        code: int,
        headers: Optional[Dict[str, str]] = None,
    ) -> Tuple[Response, int]:
        """Internal: membangun Flask Response dengan orjson."""
        response = Response(
            orjson.dumps(
                body,
                option=orjson.OPT_NON_STR_KEYS | orjson.OPT_SORT_KEYS,
            ),
            status=code,
            mimetype="application/json",
        )
        if headers:
            response.headers.update(headers)
        return response, code

    @staticmethod
    def success(
        data: Any = None,
        message: str = "OK",
        code: int = 200,
        meta: Optional[Dict[str, Any]] = None,
    ) -> Tuple[Response, int]:
        """
        Respons sukses (2xx).
        """
        body: Dict[str, Any] = {"status": "success", "message": message}
        if data is not None:
            body["data"] = data
        if meta is not None:
            body["meta"] = meta
        return BaseResponse._make_response(body, code)

    @staticmethod
    def fail(
        message: str = "Bad Request",
        code: int = 400,
    ) -> Tuple[Response, int]:
        """
        Respons kegagalan client-side (4xx).
        """
        return BaseResponse._make_response(
            {"status": "fail", "message": message},
            code,
        )

    @staticmethod
    def error(
        message: str = "Internal Server Error",
        code: int = 500,
    ) -> Tuple[Response, int]:
        """
        Respons kegagalan server-side (5xx).
        """
        return BaseResponse._make_response(
            {"status": "error", "message": message},
            code,
        )

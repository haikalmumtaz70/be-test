"""
Helper untuk parsing request pada endpoint Flask.

Import:
    from app.shared.helpers.request_helper import (
        parse_json_body,
        parse_pagination,
        parse_optional_filters,
    )

Contoh penggunaan:
    # 1) Parse & validasi JSON body
    payload = parse_json_body(ProductCreateRequest)

    # 2) Pagination
    page, per_page = parse_pagination(default_page=1, max_per_page=50)

    # 3) Filter query opsional
    filters = parse_optional_filters(
        "category_id", "search", "min_price",
        cast_map={"category_id": int, "min_price": float}
    )
"""

from typing import Any, TypeVar

from app.middleware import AppError
from flask import request
from pydantic import BaseModel, ValidationError

T = TypeVar("T", bound=BaseModel)


def parse_json_body(schema_cls: type[T]) -> T:
    """
    Parse & memvalidasi JSON body dengan Pydantic.

    Args:
        schema_cls: Pydantic model yang ingin divalidasi.

    Returns:
        Instance model yang sudah tervalidasi.

    Raises:
        AppError(400) jika body kosong atau JSON tidak valid.
        AppError(400) jika validasi Pydantic gagal.
    """
    raw = request.get_json(silent=True)
    if raw is None:
        raise AppError("JSON body required", 400)
    try:
        return schema_cls.model_validate(raw)
    except ValidationError as exc:
        raise AppError(str(exc), 400) from exc


def parse_pagination(
    *,
    default_page: int = 1,
    default_per_page: int = 10,
    max_per_page: int = 100,
) -> tuple[int, int]:
    """
    Mengambil parameter `page` dan `per_page` dari query-string.

    Args:
        default_page    : nilai default jika `page` tidak ada.
        default_per_page: nilai default jika `per_page` tidak ada.
        max_per_page    : batas maksimum `per_page`.

    Returns:
        Tuple (page, per_page) yang sudah dibatasi.
    """
    page = max(request.args.get("page", default_page, type=int), 1)
    per_page = min(
        max(request.args.get("per_page", default_per_page, type=int), 1),
        max_per_page,
    )
    return page, per_page


def parse_optional_filters(
    *keys: str,
    cast_map: dict[str, type[Any]] | None = None,
) -> dict[str, Any]:
    """
    Mengambil filter query-string secara dinamis.

    Args:
        keys    : nama-nama parameter yang ingin diambil.
        cast_map: pemetaan {key: callable} untuk konversi tipe.

    Returns:
        Dict berisi hanya key yang ada di query-string; None atau key yang hilang diabaikan.
    """
    cast_map = cast_map or {}
    result = {}
    for key in keys:
        val = request.args.get(key)
        if val is not None:
            caster = cast_map.get(key)
            result[key] = caster(val) if caster else val
    return result

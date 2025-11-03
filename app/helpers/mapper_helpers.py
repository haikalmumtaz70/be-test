"""
Mapper ultra-ringan dan type-safe: dict / SQL row ➜ Pydantic DTO.

Import:
    from app.shared.helpers.mapper_helper import record_to_dto, MapperError

Contoh penggunaan:
    # 1) Mapping 1-ke-1
    user_dto = record_to_dto(row, UserResponse)

    # 2) Alias kolom database
    product_dto = record_to_dto(
        row,
        ProductResponse,
        aliases={"category_name": "cat_name"}
    )

    # 3) Menambah field saat runtime
    product_dto = record_to_dto(
        row,
        ProductResponse,
        extras={"category_name": row.get("category_name")}
    )
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class MapperError(ValueError):
    """Dilempar ketika mapping dict ➜ Pydantic gagal."""


def record_to_dto(
    record: Dict[str, Any],
    dto_cls: type[T],
    *,
    aliases: Dict[str, str] | None = None,
    extras: Dict[str, Any] | None = None,
    datetime_iso: bool = True,
) -> T:
    """
    Memetakan dict biasa / baris SQL ke model Pydantic.

    Args:
        record        : dict hasil query / cache Redis.
        dto_cls       : kelas Pydantic target.
        aliases       : pemetaan {kolom_db: field_dto}.
        extras        : menyuntikkan field tambahan (saat runtime).
        datetime_iso  : konversi otomatis datetime → string ISO.

    Returns:
        Instance dto_cls yang sudah tervalidasi.

    Raises:
        MapperError jika konversi gagal.
    """
    aliases = aliases or {}
    extras = extras or {}

    # 1) apply aliases + extras
    mapped = {aliases.get(k, k): v for k, v in record.items()}
    mapped.update(extras)

    # 2) auto-iso datetime
    if datetime_iso:
        for k, v in mapped.items():
            if isinstance(v, datetime):
                mapped[k] = v.isoformat()

    try:
        return dto_cls(**mapped)
    except Exception as exc:
        raise MapperError(f"Mapping failed: {exc}") from exc

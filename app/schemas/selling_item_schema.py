from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict, Any, List
from uuid import UUID
from decimal import Decimal


# =======================================================================
# SCHEMAS UNTUK SELLING ITEM
# =======================================================================

class SellingItemFilterSchema(BaseModel):
    """
    Schema untuk memvalidasi query filter GET /selling-items
    """
    page: Optional[int] = Field(1, ge=1)
    per_page: Optional[int] = Field(10, ge=1, le=100)
    search: Optional[str] = Field(None, description="Kata kunci pencarian item_name")
    sort_by: Optional[str] = Field("created_at")
    sort_order: Optional[str] = Field("desc")

    @field_validator('sort_by')
    @classmethod
    def validate_sort_by(cls, v):
        allowed = ['item_name', 'unit', 'selling_price', 'created_at']
        if v is not None and v not in allowed:
            raise ValueError(f'sort_by harus salah satu dari: {", ".join(allowed)}')
        return v

    @field_validator('sort_order')
    @classmethod
    def validate_sort_order(cls, v):
        if v is not None and v not in ['asc', 'desc']:
            raise ValueError('sort_order harus "asc" atau "desc"')
        return v


class SellingItemCreateSchema(BaseModel):
    """
    Schema untuk memvalidasi body payload POST /selling-items
    """
    item_name: str = Field(..., min_length=3, max_length=255, description="Nama item yang dijual")
    sku_code: Optional[str] = Field(None, min_length=1, max_length=100, description="Kode unik SKU")
    unit: str = Field(..., min_length=1, max_length=255, description="Satuan penjualan")
    barcode_number: Optional[str] = Field(None, description="Nomor barcode jika ada")
    description: Optional[str] = Field(None, description="deskripsi jika ada")
    photo: Optional[str] = Field(None, description="URL foto item")
    custom: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Custom field tambahan")
    selling_price: Decimal = Field(..., description="Harga jual item (gunakan format desimal, bukan float)")
    tags: Optional[List[str]] = Field(default_factory=list) 

    @field_validator('selling_price')
    @classmethod
    def validate_price(cls, v):
        if v < 0:
            raise ValueError("selling_price tidak boleh negatif")
        return v


class SellingItemUpdateSchema(BaseModel):
    """
    Schema untuk memvalidasi body payload PUT/PATCH /selling-items/{id}
    Semua field opsional.
    """
    item_name: Optional[str] = Field(None, min_length=3, max_length=255)
    unit: Optional[str] = Field(None, min_length=1, max_length=255)
    selling_price: Optional[Decimal] = Field(None, description="Harga jual item (desimal)")

    @field_validator('selling_price')
    @classmethod
    def validate_price(cls, v):
        if v is not None and v < 0:
            raise ValueError("selling_price tidak boleh negatif")
        return v

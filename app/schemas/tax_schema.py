from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from uuid import UUID

#
# =======================================================================
# SCHEMAS UNTUK TAX
# =======================================================================
#

class TaxFilterSchema(BaseModel):
    """
    Schema untuk memvalidasi query filter GET /tax
    """
    page: Optional[int] = Field(1, ge=1)
    per_page: Optional[int] = Field(10, ge=1, le=100)
    search: Optional[str] = Field(None, description="Kata kunci pencarian untuk tax_name")
    sort_by: Optional[str] = Field("created_at")
    sort_order: Optional[str] = Field("desc")
    is_active: Optional[bool] = Field(None)

    @field_validator('sort_by')
    @classmethod
    def validate_sort_by(cls, v):
        allowed = ['tax_name', 'tax_percentage', 'created_at']
        if v not in allowed:
            raise ValueError(f'sort_by harus salah satu dari: {", ".join(allowed)}')
        return v


class TaxCreateSchema(BaseModel):
    business_id: UUID
    ting_id: UUID
    tax_name: str = Field(..., min_length=3, max_length=255)
    tax_percentage: float = Field(..., ge=0.01, le=100.0)
    is_active: bool = Field(True)


class TaxUpdateSchema(BaseModel):
    """
    Schema untuk memvalidasi body payload PUT /tax/{id}
    Semua field opsional.
    """
    tax_name: Optional[str] = Field(None, min_length=3, max_length=255)
    tax_percentage: Optional[float] = Field(None, ge=0.01, le=100.0)
    is_active: Optional[bool] = Field(None)

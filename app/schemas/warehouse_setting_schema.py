from pydantic import BaseModel, Field, field_validator
from typing import Optional
from uuid import UUID

#
# =======================================================================
# SCHEMAS UNTUK WAREHOUSE SETTING
# =======================================================================
#

class WarehouseSettingFilterSchema(BaseModel):
    """
    Schema untuk memvalidasi query filter GET /warehouse-settings
    """
    page: Optional[int] = Field(1, ge=1)
    per_page: Optional[int] = Field(10, ge=1, le=100)
    sort_by: Optional[str] = Field("created_at")
    sort_order: Optional[str] = Field("desc")

    @field_validator('sort_by')
    @classmethod
    def validate_sort_by(cls, v):
        allowed = ['order_priority', 'created_at']
        if v not in allowed:
            raise ValueError(f'sort_by harus salah satu dari: {", ".join(allowed)}')
        return v


class WarehouseSettingCreateSchema(BaseModel):
    business_id: UUID
    ting_id: UUID
    warehouse_id: UUID
    order_priority: int = Field(..., ge=1)


class WarehouseSettingUpdateSchema(BaseModel):
    """
    Schema untuk memvalidasi body payload PUT /warehouse-settings/{id}
    Semua field opsional.
    """
    warehouse_id: Optional[UUID] = None
    order_priority: Optional[int] = Field(None, ge=1)

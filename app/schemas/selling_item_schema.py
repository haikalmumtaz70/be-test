from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID

#
# =======================================================================
# SCHEMAS UNTUK PAYMENT CHANNEL
# =======================================================================
#

class PaymentChannelFilterSchema(BaseModel):
    """
    Schema untuk memvalidasi query filter GET /payment-channels
    """
    page: Optional[int] = Field(1, ge=1)
    per_page: Optional[int] = Field(10, ge=1, le=100)
    search: Optional[str] = Field(None, description="Kata kunci pencarian untuk nama channel")
    sort_by: Optional[str] = Field("created_at")
    sort_order: Optional[str] = Field("desc")
    is_active: Optional[bool] = Field(None)

    @field_validator('sort_by')
    @classmethod
    def validate_sort_by(cls, v):
        allowed = ['channel_name', 'is_cash', 'is_payment_gateway', 'created_at']
        if v is not None and v not in allowed:
            raise ValueError(f'sort_by harus salah satu dari: {", ".join(allowed)}')
        return v

    @field_validator('sort_order')
    @classmethod
    def validate_sort_order(cls, v):
        if v is not None and v not in ['asc', 'desc']:
            raise ValueError('sort_order must be "asc" or "desc"')
        return v


class PaymentChannelCreateSchema(BaseModel):
    business_id: UUID
    ting_id: UUID
    channel_name: str = Field(..., min_length=3, max_length=255)
    is_cash: bool = Field(default=False)
    is_payment_gateway: bool = Field(default=False)
    key: Optional[Dict[str, Any]] = Field(default_factory=dict)
    payment_method: Optional[Dict[str, Any]] = Field(default_factory=dict)
    notes: Optional[str] = None
    image: Optional[str] = None
    is_active: bool = Field(True)


class PaymentChannelUpdateSchema(BaseModel):
    """
    Schema untuk memvalidasi body payload PUT /payment-channels/{id}
    Semua field opsional.
    """
    channel_name: Optional[str] = Field(None, min_length=3, max_length=255)
    is_cash: Optional[bool] = None
    is_payment_gateway: Optional[bool] = None
    key: Optional[Dict[str, Any]] = None
    payment_method: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None
    image: Optional[str] = None
    is_active: Optional[bool] = None

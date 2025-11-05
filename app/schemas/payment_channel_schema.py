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


class PaymentChannelCreateSchemaGeneral(BaseModel):
    channel_name: str = Field(..., min_length=3, max_length=255)
    is_cash: bool = Field(default=False)
    is_payment_gateway: bool = Field(default=False)
    key: Optional[Dict[str, Any]] = Field(default_factory=dict)
    payment_method: Optional[Dict[str, Any]] = Field(default_factory=dict)
    notes: Optional[str] = None
    image: Optional[str] = None
    is_active: bool = Field(True)
    
class PaymentChannelCreateSchemaGateway(BaseModel):
    channel_name: str = Field(..., min_length=3, max_length=255)
    is_cash: bool = Field(default=False)
    is_payment_gateway: bool = Field(default=False)
    key: Dict[str, Any] = Field(...)
    payment_method: Dict[str, Any] = Field(...)
    notes: Optional[str] = None
    image: Optional[str] = None
    is_active: bool = Field(True)


class PaymentChannelUpdateSchemaGeneral(BaseModel):
    """
    Schema untuk memvalidasi body PUT /payment-channels/{id}
    Semua field wajib dikirim. Jika ada yang hilang, beri tahu field mana.
    """
    channel_name: str = Field(..., min_length=3, max_length=255)
    is_cash: bool = Field(default=True)
    is_payment_gateway: bool = Field(default=False)
    key: Optional[Dict[str, Any]] = Field(default_factory=dict)
    payment_method: Optional[Dict[str, Any]] = Field(default_factory=dict)
    notes: str = Field(...)
    image: Optional[str] = None
    is_active: bool = Field(default=True)

    # 🔍 Validator untuk tiap field wajib
    @field_validator("channel_name", "is_cash", "is_payment_gateway", "key", 
                     "payment_method", "notes", "image", "is_active", mode="before")
    @classmethod
    def check_required(cls, v, field):
        if v is None:
            raise ValueError(f"Field '{field.name}' wajib dikirim dan tidak boleh kosong.")
        return v
class PaymentChannelUpdateSchemaGateway(BaseModel):
    """
    Schema untuk memvalidasi body PUT /payment-channels/{id}
    Semua field wajib dikirim. Jika ada yang hilang, beri tahu field mana.
    """
    channel_name: str = Field(..., min_length=3, max_length=255)
    is_cash: bool =  Field(default=False)
    is_payment_gateway: bool = Field(default=False)
    key: Dict[str, Any] = Field(...)
    payment_method: Dict[str, Any] = Field(...)
    notes: str = Field(...)
    image: Optional[str] = None
    is_active: bool = Field(default=True)

    # 🔍 Validator untuk tiap field wajib
    @field_validator("channel_name", "is_cash", "is_payment_gateway", "key", 
                     "payment_method", "notes", "image", "is_active", mode="before")
    @classmethod
    def check_required(cls, v, field):
        if v is None:
            raise ValueError(f"Field '{field.name}' wajib dikirim dan tidak boleh kosong.")
        return v
    
class PaymentChannelUpdateSchemaStatus(BaseModel):
    """
    Schema untuk memvalidasi body PUT /payment-channels/{id}
    Semua field wajib dikirim. Jika ada yang hilang, beri tahu field mana.
    """
    ""
    channel_name: Optional[str] = None
    is_cash: Optional[bool] = None
    is_payment_gateway: Optional[bool] = None
    key: Optional[Dict[str, Any]] =  Field(default_factory=dict)
    payment_method: Optional[Dict[str, Any]] =  Field(default_factory=dict)
    notes: Optional[str] = None
    image: Optional[str] = None
    is_active: bool = Field(...)

    # ✅ Validator hanya untuk is_active
    @field_validator("is_active", mode="before")
    @classmethod
    def validate_is_active(cls, v):
        if v is None:
            raise ValueError("Field 'is_active' wajib dikirim dan tidak boleh kosong.")
        return v
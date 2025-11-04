from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal
from app.models.models import TypeRole
from uuid import UUID

#
# =======================================================================
# SCHEMAS UNTUK STATUS
# =======================================================================
#

class StatusFilterSchema(BaseModel):
    """
    Schema untuk memvalidasi query filter GET /status
    """
    page: Optional[int] = Field(1, ge=1)
    per_page: Optional[int] = Field(10, ge=1, le=100)
    search: Optional[str] = Field(None, description="Kata kunci pencarian untuk status_name")
    sort_by: Optional[str] = Field("created_at")
    sort_order: Optional[str] = Field("desc")
    type: Optional[Literal["Sales", "Return"]] = None
    is_active: Optional[bool] = None

    @field_validator('sort_by')
    @classmethod
    def validate_sort_by(cls, v):
        allowed = ['status_name', 'type', 'created_at']
        if v not in allowed:
            raise ValueError(f'sort_by harus salah satu dari: {", ".join(allowed)}')
        return v


class StatusCreateSchema(BaseModel):
    type: TypeRole
    status_name: str = Field(..., min_length=3, max_length=255)
    is_default: bool = Field(default=True)
    is_active: bool = Field(default=True)
    
    @field_validator('type', mode='before')
    def validate_type_role(cls, v):
        if isinstance(v, str):
            v = v.upper()
            allowed = [role.value for role in TypeRole]
            if v not in allowed:
                raise ValueError(f"Invalid type '{v}', must be one of {allowed}")
            return TypeRole(v)
        return v

    class Config:
        use_enum_values = True


class StatusUpdateSchema(BaseModel):
    """
    Schema untuk memvalidasi body payload PATCH /setting-status/{id}
    Semua field wajib diisi.
    """
    type: Literal["Sales", "Return"] = Field(..., description="Tipe status, hanya boleh 'Sales' atau 'Return'")
    status_name: str = Field(..., min_length=3, max_length=255, description="Nama status")
    is_default: bool = Field(..., description="Apakah status ini menjadi default")
    is_active: bool = Field(..., description="Apakah status ini aktif atau tidak")

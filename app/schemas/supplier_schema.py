from pydantic import BaseModel, EmailStr, field_validator
from pydantic_core.core_schema import ValidationInfo
from typing import Optional
from app.schemas.province_schema import ProvinceResponse
from app.schemas.district_schema import DistrictResponse
from uuid import UUID

class SupplierBase(BaseModel):
    company_name: str
    tax_id: Optional[str] = None
    contact_person: Optional[str] = None
    phone_number: Optional[str] = None
    email: EmailStr
    address_line: str

    @field_validator(
        "company_name", "address_line"
    )
    @classmethod
    def not_blank(cls, v: Optional[str], info: ValidationInfo) -> str:
        if v is not None and not v.strip():
            raise ValueError(f"{info.field_name} can not be blank")
        return v if v is None else v.strip()

    @field_validator(
        "tax_id", "contact_person", "phone_number"
    )
    @classmethod
    def blank_to_none(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v = v.strip()
        return v if v else None

class SupplierCreate(SupplierBase):
    province_id: UUID
    district_id: Optional[UUID] = None

class SupplierResponse(SupplierBase):
    province: ProvinceResponse
    district: Optional[DistrictResponse] = None
    id: UUID

    class Config:
        from_attributes = True
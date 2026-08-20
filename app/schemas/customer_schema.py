from pydantic import BaseModel, EmailStr, field_validator
from pydantic_core.core_schema import ValidationInfo
from typing import Optional
from uuid import UUID
from app.schemas.district_schema import DistrictResponse
from app.schemas.province_schema import ProvinceResponse

class CustomerBase(BaseModel):
    name: str
    phone_number: str
    email: EmailStr
    address_line: str

    @field_validator(
        "name", "phone_number", "address_line"
    )
    @classmethod
    def not_blank(cls, v: str, info: ValidationInfo) -> str:
        if not v.strip():
            raise ValueError(f"{info.field_name} can not be blank")
        return v.strip()

class CustomerCreate(CustomerBase):
    province_id: UUID
    district_id: Optional[UUID] = None


class CustomerResponse(CustomerBase):
    id: UUID
    province: ProvinceResponse
    district: Optional[DistrictResponse] = None

    class Config:
        from_attributes = True
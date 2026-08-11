from pydantic import BaseModel, EmailStr
from typing import Optional
from app.schemas.provinceSchema import ProvinceResponse
from app.schemas.districtSchema import DistrictResponse
from uuid import UUID

class SupplierBase(BaseModel):
    company_name: str
    tax_id: str
    contact_person: str
    phone_number: str
    email: EmailStr
    address_line: str

class SupplierCreate(SupplierBase):
    province_id: UUID
    district_id: Optional[UUID] = None

class SupplierResponse(SupplierBase):
    province: ProvinceResponse
    district: DistrictResponse
    id: UUID

    class Config:
        from_attributes = True
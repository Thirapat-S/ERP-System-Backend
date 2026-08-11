from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from app.schemas.districtSchema import DistrictResponse
from app.schemas.provinceSchema import ProvinceResponse

class CustomerBase(BaseModel):
    name: str
    phone_number: str
    email: str
    address_line: str


class CustomerCreate(CustomerBase):
    province_id: UUID
    district_id: Optional[UUID] = None


class CustomerResponse(CustomerBase):
    id: UUID
    province: ProvinceResponse
    district: Optional[DistrictResponse] = None

    class Config:
        from_attributes = True
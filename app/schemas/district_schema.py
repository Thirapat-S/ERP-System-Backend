from pydantic import BaseModel
from uuid import UUID

class ProvinceNested(BaseModel):
    id: UUID
    name_th: str
    name_en: str

    class config:
        from_attributes = True

class DistrictBase(BaseModel):
    name_th: str
    name_en: str
    province_id: UUID
    postal_code: str

class DistrictResponse(DistrictBase):
    id: UUID
    province: ProvinceNested

    class Config:
        from_attributes = True
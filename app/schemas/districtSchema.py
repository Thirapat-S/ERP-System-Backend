from pydantic import BaseModel
from uuid import UUID

class DistrictBase(BaseModel):
    name_th: str
    name_en: str
    province_id: UUID
    postal_code: str

class DistrictResponse(DistrictBase):
    id: UUID

    class Config:
        from_attributes = True
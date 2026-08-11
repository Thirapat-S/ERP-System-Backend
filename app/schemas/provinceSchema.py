from pydantic import BaseModel
from uuid import UUID

class ProvinceBase(BaseModel):
    name_th: str
    name_en: str

class ProvinceResponse(ProvinceBase):
    id: UUID

    class Config:
        from_attributes = True
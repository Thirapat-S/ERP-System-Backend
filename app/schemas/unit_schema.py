from pydantic import BaseModel
from uuid import UUID

class UnitBase(BaseModel):
    name_th: str
    name_en: str
    symbol: str

class UnitCreate(UnitBase):
    pass

class UnitResponse(UnitBase):
    id: UUID

    class Config:
        from_attribute = True
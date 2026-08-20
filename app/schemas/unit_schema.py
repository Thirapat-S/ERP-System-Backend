from pydantic import BaseModel
import uuid

class UnitBase(BaseModel):
    name_th: str
    name_en: str
    symbol: str

class UnitCreate(UnitBase):
    pass

class UnitResponse(UnitBase):
    id: uuid.UUID

    class Config:
        from_attribute = True
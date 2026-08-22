from pydantic import BaseModel, Field, field_validator
from pydantic_core.core_schema import ValidationInfo
from uuid import UUID
from decimal import Decimal

class ProductNested(BaseModel):
    sku: str
    name: str
    type: str

class BomHeaderBase(BaseModel):
    product_id: UUID
    version: str
    output_qty: Decimal = Field(max_digits=10, decimal_places=2)
    is_active: bool

    @field_validator("version")
    @classmethod
    def not_blank(cls, v: str, info: ValidationInfo):
        if not v.strip():
            raise ValueError(f"{info.field_name} can not be blank")
        return v.strip()

class BomHeaderCreate(BomHeaderBase):
    pass

class BomHeaderResponse(BomHeaderBase):
    id: UUID
    product: ProductNested

    class Config:
        from_attributes = True
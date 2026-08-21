from pydantic import BaseModel, Field, field_validator
from pydantic_core.core_schema import ValidationInfo
from decimal import Decimal
from typing import Optional
import enum
from uuid import UUID

class ProductTypes(str, enum.Enum):
    raw_material = "raw_material"
    finished_good = "finished_good"
    semi_finished = "semi_finished"

class CategoryNested(BaseModel):
    id: UUID
    name_th: str
    name_en: str

class UnitNested(BaseModel):
    id: UUID
    name_th: str
    name_en: str

class ProductBase(BaseModel):
    sku: str
    name: str
    type: ProductTypes
    category_id: UUID
    unit_id: UUID
    cost_price: Decimal = Field(max_digits=10, decimal_places=2)
    sale_price: Decimal | None = Field(default=None, max_digits=10, decimal_places=2)
    reorder_point: Decimal | None = Field(default=None, max_digits=10, decimal_places=2)
    is_active: bool

    @field_validator("sku", "name")
    @classmethod
    def not_blank(cls, v: str, info: ValidationInfo):
        if not v.strip():
            raise ValueError(f"{info.field_name} cannot be blank")
        return v.strip()

class ProductCreate(ProductBase):
    pass

class ProductResponse(ProductBase):
    id: UUID

    category: CategoryNested
    unit: UnitNested

    class Config:
        from_attributes = True
from pydantic import BaseModel, Field
from decimal import Decimal
import enum
import uuid

class ProductTypes(str, enum.Enum):
    raw_material = "raw_material"
    finished_good = "finished_good"
    semi_finished = "semi_finished"

class CategoryNested(BaseModel):
    id: uuid.UUID
    name_th: str
    name_en: str

class UnitNested(BaseModel):
    id: uuid.UUID
    name_th: str
    name_en: str

class ProductBase(BaseModel):
    sku: str
    name: str
    type: ProductTypes
    category_id: uuid.UUID
    unit_id: uuid.UUID
    cost_price: Decimal = Field(max_digits=10, decimal_places=2)
    sale_price: Decimal = Field(max_digits=10, decimal_places=2)
    reorder_point: Decimal = Field(max_digits=10, decimal_places=2)
    is_active: bool

class ProductCreate(ProductBase):
    pass

class ProducResponse(ProductBase):
    id: uuid.UUID

    category: CategoryNested
    unit: UnitNested
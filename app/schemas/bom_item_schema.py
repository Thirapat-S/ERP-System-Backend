from pydantic import BaseModel, Field
from uuid import UUID
from decimal import Decimal

class BomHeaderNested(BaseModel):
    product_id: UUID
    version: str
    output_qty: Decimal = Field(max_digits=10, decimal_places=2)
    is_active: bool

class MaterialNested(BaseModel):
    sku: str
    name: str
    category_id: UUID
    unit_id: UUID
    cost_price: Decimal = Field(max_digits=10, decimal_places=2)
    sale_price: Decimal | None = Field(default=None, max_digits=10, decimal_places=2)
    reorder_point: Decimal | None = Field(default=None, max_digits=10, decimal_places=2)
    is_active: bool

class BomItemBase(BaseModel):
    bom_header_id: UUID
    material_id: UUID
    quantity: Decimal = Field(max_digits=10, decimal_places=2)

class BomItemCreate(BomItemBase):
    pass

class BomItemResponse(BomItemBase):
    id: UUID

    bom_header: BomHeaderNested
    material: MaterialNested

    class Config:
        from_attributes = True
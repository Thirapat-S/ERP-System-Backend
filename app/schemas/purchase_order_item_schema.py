from pydantic import BaseModel, Field
from uuid import UUID
from decimal import Decimal
from datetime import datetime

class PurchaseOrderNested(BaseModel):
    po_number: str
    supplier_id: UUID
    status: str
    order_date: datetime
    expected_data: datetime | None
    created_by: UUID

class MaterialNested(BaseModel):
    sku: str
    name: str
    category_id: UUID
    unit_id: UUID
    cost_price: Decimal = Field(max_digits=10, decimal_places=2)
    sale_price: Decimal | None = Field(default=None, max_digits=10, decimal_places=2)
    reorder_point: Decimal | None = Field(default=None, max_digits=10, decimal_places=2)
    is_active: bool

class PurchaseOrderItemBase(BaseModel):
    purchase_order_id: UUID
    material_id: UUID
    quantity: Decimal = Field(max_digits=10, decimal_places=2)
    unit_price: Decimal = Field(max_digits=10, decimal_places=2)

class PurchaseOrderItemCreate(PurchaseOrderItemBase):
    pass

class PurchaseOrderItemResponse(PurchaseOrderItemBase):
    id: UUID
    purchase_order: PurchaseOrderNested
    material: MaterialNested

    class Config:
        from_attributes = True
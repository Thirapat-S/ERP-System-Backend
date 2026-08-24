from pydantic import BaseModel, EmailStr, field_validator
from pydantic_core.core_schema import ValidationInfo
from uuid import UUID
from datetime import datetime
from typing import Optional
import enum

class SupplierNested(BaseModel):
    company_name: str
    tax_id: Optional[str] = None
    contact_person: Optional[str] = None
    phone_number: Optional[str] = None
    email: EmailStr
    address_line: str

class CreatorNested(BaseModel):
    username: str
    full_name: str
    role_id: UUID

class PurchaseOrderStatus(str, enum.Enum):
    draft = "draft"
    ordered = "ordered"
    partially_recived = "partially_received"
    received = "received"
    cancelled = "cancelled"

class PurchaseOrderBase(BaseModel):
    po_number: str
    supplier_id: UUID
    status: PurchaseOrderStatus
    order_date: datetime
    expected_date: Optional[datetime] | None
    created_by: UUID

    @field_validator("po_number", "status")
    @classmethod
    def not_blank(cls, v: str, info: ValidationInfo) -> str:
        if not v.strip():
            raise ValueError(f"{info.field_name} can not be blank")
        return v.strip()

class PurchaseOrderCreate(PurchaseOrderBase):
    pass

class PurchaseOrderResponse(PurchaseOrderBase):
    id: UUID
    supplier: SupplierNested
    creator: CreatorNested

    class Config:
        from_attributes = True
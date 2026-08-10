from pydantic import BaseModel
from typing import Optional
from uuid import UUID


class ContactInfo(BaseModel):
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None


class CustomerBase(BaseModel):
    name: str
    contact_info: ContactInfo


class CustomerCreate(CustomerBase):
    pass


class CustomerResponse(CustomerBase):
    id: UUID

    class Config:
        from_attributes = True
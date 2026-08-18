from pydantic import BaseModel, field_validator
from pydantic_core.core_schema import ValidationInfo
from uuid import UUID
from datetime import datetime
from typing import Optional

class UserBase(BaseModel):
    username: str
    full_name: str
    role_id: UUID

    @field_validator(
        "username", "full_name"
    )
    @classmethod
    def not_blank(cls, v: str, info: ValidationInfo) -> str:
        if not v.strip():
            raise ValueError(f"{info.field_name} can not be blank")
        return v.strip()

class UserUpdate(BaseModel):
    username: Optional[str] = None
    full_name: Optional[str] = None
    role_id: Optional[UUID] = None
    password_plaintext: Optional[str] = None

    @field_validator("username", "full_name", "password_plaintext")
    @classmethod
    def not_blank_if_provide(cls, v: Optional[str], info: ValidationInfo) -> Optional[str]:
        if v is not None and not v.strip():
            raise ValueError(f"{info.field_name} can not be blank")
        return v

class UserCreate(UserBase):
    password_plaintext: str

    @field_validator("password_plaintext")
    @classmethod
    def password_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("password can not be blank")
        return v

class UserResponse(UserBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
from pydantic import BaseModel, field_validator
from pydantic_core.core_schema import ValidationInfo
import uuid

class ProductCategoryBase(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def not_blank(cls, v: str, info: ValidationInfo) -> str:
        if not v.strip():
            raise ValueError(f"{info.field_name} can not be blank")
        return v.strip()

class ProductCategoryCreate(ProductCategoryBase):
    pass

class ProductCategoryResponse(ProductCategoryBase):
    id: uuid.UUID

    class Config:
        from_attribute = True
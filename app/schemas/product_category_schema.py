from pydantic import BaseModel, field_validator
from pydantic_core.core_schema import ValidationInfo
from uuid import UUID

class ProductCategoryBase(BaseModel):
    name_th: str
    name_en: str

    @field_validator("name_th", "name_en")
    @classmethod
    def not_blank(cls, v: str, info: ValidationInfo) -> str:
        if not v.strip():
            raise ValueError(f"{info.field_name} can not be blank")
        return v.strip()

class ProductCategoryCreate(ProductCategoryBase):
    pass

class ProductCategoryResponse(ProductCategoryBase):
    id: UUID

    class Config:
        from_attribute = True
from pydantic import BaseModel, field_validator
from uuid import UUID

class RoleBase(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def name_must_be_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("name must not be empty or blank")
        return v.strip()

class RoleCreate(RoleBase):
    pass

class RoleResponse(RoleBase):
    id: UUID

    class Config:
        from_attributes = True
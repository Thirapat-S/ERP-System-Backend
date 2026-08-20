from pydantic import BaseModel, field_validator
from pydantic_core.core_schema import ValidationInfo

class LoginRequest(BaseModel):
    username: str
    password: str

    @field_validator("username", "password")
    @classmethod
    def not_blank(cls, v: str, info: ValidationInfo) -> str:
        if not v.strip():
            raise ValueError(f"{info.field_name} can not be blank")
        return v.strip()
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

class RegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    full_name: str = Field(min_length=2, max_length=160)
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    account_type: Literal["individual", "company"] = "individual"
    company_name: str | None = Field(default=None, min_length=2, max_length=160)

    @model_validator(mode="after")
    def validate_company_name(self):
        if self.account_type == "company" and not self.company_name:
            raise ValueError("company_name is required for company accounts")
        if self.account_type == "individual" and self.company_name:
            raise ValueError("company_name is only valid for company accounts")
        return self

class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    full_name: str
    email: EmailStr
    account_type: str
    company_id: str | None
    is_admin: bool

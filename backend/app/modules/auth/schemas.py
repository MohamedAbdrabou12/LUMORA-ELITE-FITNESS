import uuid
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.core.phone import normalize_phone

Purpose = Literal["login", "signup"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class OtpRequest(Strict):
    model_config = ConfigDict(
        json_schema_extra={"examples": [{"email": "sara@example.com", "purpose": "login"}]}
    )

    email: EmailStr = Field(max_length=254)
    purpose: Purpose = "login"


class OtpVerify(Strict):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {"email": "sara@example.com", "code": "123456", "purpose": "login"},
                {
                    "email": "sara@example.com",
                    "code": "123456",
                    "purpose": "signup",
                    "full_name": "Sara Example",
                    "phone": "+971 50 000 0000",
                },
            ]
        }
    )

    email: EmailStr = Field(max_length=254)
    code: str = Field(pattern=r"^\d{6}$")
    purpose: Purpose = "login"
    # Required for signup of a new account; ignored otherwise.
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    phone: str | None = Field(default=None, min_length=6, max_length=32)

    @field_validator("phone")
    @classmethod
    def _phone(cls, value: str | None) -> str | None:
        return None if value is None else normalize_phone(value)

    @field_validator("full_name")
    @classmethod
    def _name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not any(ch.isalpha() for ch in value):
            raise ValueError("Enter your full name.")
        return " ".join(value.split())


class OtpRequested(BaseModel):
    message: str = (
        "If this email can be used to sign in, we've sent a 6-digit code. It expires in 10 minutes."
    )


class UserOut(BaseModel):
    id: uuid.UUID
    full_name: str
    email: str
    phone: str | None
    roles: list[str]

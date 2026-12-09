
from typing import Literal

from pydantic import BaseModel, EmailStr, ConfigDict, field_validator


PortalRole = Literal[
    "student_council",
    "staff",
    "admin"
]


class OTPRequest(BaseModel):
    email: EmailStr

    model_config = ConfigDict(
        str_strip_whitespace=True
    )


class OTPVerification(BaseModel):
    email: EmailStr
    otp: str
    role: PortalRole

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    @field_validator("otp")
    @classmethod
    def validate_otp(cls, value):
        if not value.isdigit() or len(value) != 6:
            raise ValueError("OTP must contain exactly 6 digits.")

        return value

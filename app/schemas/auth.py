from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class LoginIngestIn(BaseModel):
    username: str = Field(min_length=1, max_length=20)
    password: str = Field(min_length=4, max_length=20)
    captcha_code: str = Field(min_length=4, max_length=8)
    captcha_id: str = Field(min_length=1, max_length=64)

    @field_validator("username", "captcha_code", "captcha_id")
    @classmethod
    def strip_value(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("参数不能为空")
        return cleaned


class RegisterIngestIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    username: str = Field(min_length=1, max_length=20)
    password: str = Field(min_length=4, max_length=20)
    email: EmailStr = Field(max_length=64)

    @field_validator("email", mode="after")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        return v.lower()


class TokenOut(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"

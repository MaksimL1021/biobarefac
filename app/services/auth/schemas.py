from pydantic import BaseModel, EmailStr, validator
from typing import Optional
import re
from ...core.logging import logger

class UserCreate(BaseModel):
    first_name: str
    last_name: str
    middle_name: Optional[str] = None
    phone: str
    email: EmailStr
    telegram: Optional[str] = None
    password: str

    @validator('phone')
    def validate_phone(cls, v):
        phone_regex = re.compile(r'^\+?[1-9]\d{1,14}$')
        if not phone_regex.match(v):
            raise ValueError('Invalid phone number format')
        return v

    @validator('telegram')
    def validate_telegram(cls, v):
        if v and not re.match(r'^@[A-Za-z0-9_]{5,32}$', v):
            raise ValueError('Invalid telegram username format')
        return v

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class PasswordReset(BaseModel):
    email: EmailStr
    new_password: str
    confirm_password: str

    @validator("confirm_password")
    def passwords_match(cls, v, values):
        if "new_password" in values and v != values["new_password"]:
            logger.warning(f"Passwords do not match for email: {values.get('email', 'unknown')}")
            raise ValueError("Passwords do not match")
        return v
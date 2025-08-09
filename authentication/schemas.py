from typing import Optional
from pydantic import BaseModel, EmailStr
from decimal import Decimal
from datetime import datetime
import uuid


# User schemas
class UserCreateSchema(BaseModel):
    email: Optional[EmailStr] = None
    name: Optional[str] = None
    password: Optional[str] = None


class UserLoginSchema(BaseModel):
    email: EmailStr
    password: str


class UserUpdateSchema(BaseModel):
    email: Optional[EmailStr] = None
    name: Optional[str] = None


class UserResponseSchema(BaseModel):
    id: uuid.UUID
    email: Optional[str]
    name: Optional[str]
    credit_balance: Decimal
    is_freemium: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# Settings schemas
class UserSettingsUpdateSchema(BaseModel):
    theme: Optional[str] = None
    language: Optional[str] = None
    notifications_enabled: Optional[bool] = None
    ai_model_preference: Optional[str] = None
    max_suggestions_per_request: Optional[int] = None


class UserSettingsResponseSchema(BaseModel):
    theme: str
    language: str
    notifications_enabled: bool
    ai_model_preference: str
    max_suggestions_per_request: int
    
    class Config:
        from_attributes = True


# Token schemas
class TokenCreateSchema(BaseModel):
    name: Optional[str] = "API Token"
    expires_days: Optional[int] = None


class TokenResponseSchema(BaseModel):
    token: str
    name: str
    created_at: datetime
    expires_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# Auth response schemas
class AuthResponseSchema(BaseModel):
    user: UserResponseSchema
    token: str
    message: str


class CreditBalanceResponseSchema(BaseModel):
    credit_balance: Decimal
    last_updated: datetime

from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime
from typing import Optional


# === REQUESTS ===


class UserCreate(BaseModel):
    """Schema for user registration per requirements."""
    first_name: str = Field(..., min_length=2, max_length=50)
    last_name: str = Field(..., min_length=2, max_length=50)
    middle_name: Optional[str] = Field(None, min_length=1, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)
    password_repeat: str = Field(..., description="Password confirmation")


class UserLogin(BaseModel):
    """Schema for login."""
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    """Schema for updating user profile."""
    first_name: Optional[str] = Field(None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, min_length=1, max_length=50)
    middle_name: Optional[str] = Field(None, min_length=1, max_length=50)
    email: Optional[EmailStr] = None


# === RESPONSES ===


class UserResponse(BaseModel):
    """Schema for user data in responses."""
    id: int
    first_name: str
    last_name: str
    middle_name: Optional[str] = None
    email: str
    is_active: bool
    role_id: Optional[int] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

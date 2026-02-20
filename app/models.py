"""Data models for the OAuth2 Login System."""
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, EmailStr


class OAuthProvider(str, Enum):
    """OAuth2 provider enumeration."""
    GOOGLE = "google"
    GITHUB = "github"


class UserBase(BaseModel):
    """Base user model."""
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """User creation model."""
    password: str


class User(UserBase):
    """User model."""
    id: str
    is_active: bool = True
    created_at: datetime
    
    model_config = {"from_attributes": True}


class UserInDB(User):
    """User in database model with hashed password."""
    hashed_password: str


class Token(BaseModel):
    """Token model."""
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Token data model."""
    username: Optional[str] = None

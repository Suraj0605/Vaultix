from pydantic import BaseModel, EmailStr
from typing import Optional
from enum import Enum

class Role(str, Enum):
    admin = "admin"
    user = "user"

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str

class UserInDB(BaseModel):
    id: Optional[str] = None
    email: EmailStr
    full_name: str
    hashed_password: str
    role: Role = Role.user
    is_active: bool = True

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    role: Role
    is_active: bool

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
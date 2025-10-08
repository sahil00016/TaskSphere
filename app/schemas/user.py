from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, validator
from pydantic.types import constr


# Shared properties
class UserBase(BaseModel):
    email: Optional[EmailStr] = None
    name: Optional[str] = None


# Properties to receive via API on creation
class UserCreate(UserBase):
    email: EmailStr
    password: constr(min_length=8)
    name: str
    org_id: Optional[UUID] = None


# Properties to receive via API on update
class UserUpdate(UserBase):
    password: Optional[constr(min_length=8)] = None


# Properties shared by models stored in DB
class UserInDBBase(UserBase):
    id: UUID
    org_id: Optional[UUID] = None

    class Config:
        orm_mode = True


# Additional properties to return via API
class User(UserInDBBase):
    pass


# Additional properties stored in DB
class UserInDB(UserInDBBase):
    password_hash: str
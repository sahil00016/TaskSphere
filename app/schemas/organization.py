from enum import Enum
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class OrganizationPlan(str, Enum):
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"


# Shared properties
class OrganizationBase(BaseModel):
    name: str
    plan: Optional[OrganizationPlan] = OrganizationPlan.FREE


# Properties to receive via API on creation
class OrganizationCreate(OrganizationBase):
    pass


# Properties to receive via API on update
class OrganizationUpdate(OrganizationBase):
    name: Optional[str] = None
    plan: Optional[OrganizationPlan] = None


# Properties shared by models stored in DB
class OrganizationInDBBase(OrganizationBase):
    id: UUID

    class Config:
        orm_mode = True


# Additional properties to return via API
class Organization(OrganizationInDBBase):
    pass


# Additional properties stored in DB
class OrganizationInDB(OrganizationInDBBase):
    created_at: str
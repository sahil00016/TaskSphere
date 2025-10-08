from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


# Shared properties
class WorkflowBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Name of the workflow")
    description: Optional[str] = Field(None, max_length=1000, description="Optional description of the workflow")
    schedule: Optional[str] = Field(None, description="Cron expression for scheduling the workflow")
    is_active: Optional[bool] = Field(True, description="Whether the workflow is active")


# Properties to receive via API on creation
class WorkflowCreate(WorkflowBase):
    org_id: Optional[UUID] = Field(None, description="Organization ID (will use user's org if not provided)")


# Properties to receive via API on update
class WorkflowUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="Name of the workflow")
    description: Optional[str] = Field(None, max_length=1000, description="Description of the workflow")
    schedule: Optional[str] = Field(None, description="Cron expression for scheduling the workflow")
    is_active: Optional[bool] = Field(None, description="Whether the workflow is active")


# Properties shared by models stored in DB
class WorkflowInDBBase(WorkflowBase):
    id: UUID
    user_id: UUID
    org_id: UUID

    class Config:
        orm_mode = True


# Additional properties to return via API
class Workflow(WorkflowInDBBase):
    pass


# Additional properties stored in DB
class WorkflowInDB(WorkflowInDBBase):
    created_at: str
    updated_at: str
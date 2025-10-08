from enum import Enum
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class LogStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    INFO = "info"
    WARNING = "warning"


# Shared properties
class LogBase(BaseModel):
    status: LogStatus
    message: Optional[str] = None
    error_message: Optional[str] = None
    details: Optional[str] = None


# Properties to receive via API on creation
class LogCreate(LogBase):
    workflow_id: UUID
    task_id: Optional[UUID] = None


# Properties shared by models stored in DB
class LogInDBBase(LogBase):
    id: UUID
    workflow_id: UUID
    task_id: Optional[UUID] = None
    timestamp: str

    class Config:
        orm_mode = True


# Additional properties to return via API
class Log(LogInDBBase):
    pass


# Additional properties stored in DB
class LogInDB(LogInDBBase):
    pass
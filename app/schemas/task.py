from enum import Enum
from typing import Dict, List, Optional, Union, Any
from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, Field


class TaskType(str, Enum):
    API_CALL = "api_call"
    EMAIL = "email"
    CONDITION = "condition"
    DELAY = "delay"
    GITHUB = "github"
    SLACK = "slack"
    TEAMS = "teams"
    GOOGLE_SHEETS = "google_sheets"


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"
    RETRY = "retry"  # Task is scheduled for retry
    RETRYING = "retrying"  # Task is currently being retried


class RetryStrategy(str, Enum):
    NONE = "none"  # No retries
    FIXED = "fixed"  # Fixed delay between retries
    EXPONENTIAL = "exponential"  # Exponential backoff
    LINEAR = "linear"  # Linear backoff


# Shared properties
class TaskBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Name of the task")
    type: TaskType = Field(..., description="Type of the task")
    config: Dict[str, Any] = Field(..., description="Configuration for the task")
    order_index: int = Field(..., ge=0, description="Order index of the task within the workflow")
    max_retries: Optional[int] = Field(3, ge=0, le=10, description="Maximum number of retries for the task")
    retry_delay: Optional[int] = Field(60, ge=0, description="Delay between retries in seconds")
    retry_strategy: Optional[RetryStrategy] = Field(RetryStrategy.EXPONENTIAL, description="Strategy for retrying failed tasks")
    retry_max_delay: Optional[int] = Field(3600, ge=0, description="Maximum delay between retries in seconds")
    retry_jitter: Optional[bool] = Field(True, description="Whether to add random jitter to retry delay")
    timeout: Optional[int] = Field(300, ge=0, description="Timeout for the task execution in seconds")
    depends_on: Optional[UUID] = Field(None, description="ID of the task this task depends on")
    is_active: Optional[bool] = Field(True, description="Whether the task is active")


# Properties to receive via API on creation
class TaskCreate(TaskBase):
    pass


# Properties to receive via API on update
class TaskUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="Name of the task")
    type: Optional[TaskType] = Field(None, description="Type of the task")
    config: Optional[Dict[str, Any]] = Field(None, description="Configuration for the task")
    order_index: Optional[int] = Field(None, ge=0, description="Order index of the task within the workflow")
    max_retries: Optional[int] = Field(None, ge=0, le=10, description="Maximum number of retries for the task")
    retry_delay: Optional[int] = Field(None, ge=0, description="Delay between retries in seconds")
    retry_strategy: Optional[RetryStrategy] = Field(None, description="Strategy for retrying failed tasks")
    retry_max_delay: Optional[int] = Field(None, ge=0, description="Maximum delay between retries in seconds")
    retry_jitter: Optional[bool] = Field(None, description="Whether to add random jitter to retry delay")
    timeout: Optional[int] = Field(None, ge=0, description="Timeout for the task execution in seconds")
    depends_on: Optional[UUID] = Field(None, description="ID of the task this task depends on")
    is_active: Optional[bool] = Field(None, description="Whether the task is active")


# Properties shared by models stored in DB
class TaskInDBBase(TaskBase):
    id: UUID
    workflow_id: UUID
    status: TaskStatus
    retries: int
    last_attempt_time: Optional[datetime] = None
    next_retry_time: Optional[datetime] = None
    last_failure: Optional[datetime] = None
    last_error: Optional[str] = None

    class Config:
        orm_mode = True


# Additional properties to return via API
class Task(TaskInDBBase):
    pass


# Additional properties stored in DB
class TaskInDB(TaskInDBBase):
    created_at: str
    
    
# Task creation schema
class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    task_type: TaskType
    integration_params: Dict[str, Any]
    retry_strategy: Optional[str] = "none"
    max_retries: Optional[int] = 0
    updated_at: str
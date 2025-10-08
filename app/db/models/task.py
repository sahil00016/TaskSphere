import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import Column, String, UUID, ForeignKey, DateTime, Integer, JSON, Enum as SQLEnum, Boolean, Text
from sqlalchemy.orm import relationship

from app.db.session import Base


class TaskType(str, Enum):
    API_CALL = "api_call"
    EMAIL = "email"
    CONDITION = "condition"
    DELAY = "delay"
    WEBHOOK = "webhook"
    GITHUB = "github"
    SLACK = "slack"
    GOOGLE_SHEETS = "google_sheets"
    TEAMS = "teams"
    JIRA = "jira"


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


class Task(Base):
    __tablename__ = "tasks"

    id = Column(UUID, primary_key=True, index=True, default=uuid.uuid4)
    workflow_id = Column(UUID, ForeignKey("workflows.id"))
    type = Column(SQLEnum(TaskType), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    config = Column(JSON, nullable=False)  # Task details (endpoint, payload, headers, etc.)
    order_index = Column(Integer, nullable=False)
    status = Column(SQLEnum(TaskStatus), default=TaskStatus.PENDING)
    is_active = Column(Boolean, default=True)
    
    # Retry configuration
    retries = Column(Integer, default=0)  # Current retry count
    max_retries = Column(Integer, default=3)  # Maximum retry attempts
    retry_delay = Column(Integer, default=60)  # Base time in seconds to wait before retry
    retry_strategy = Column(SQLEnum(RetryStrategy), default=RetryStrategy.EXPONENTIAL)  # Type of retry backoff
    retry_max_delay = Column(Integer, default=3600)  # Maximum delay between retries (1 hour)
    retry_jitter = Column(Boolean, default=True)  # Add random jitter to retry delay
    last_attempt_time = Column(DateTime, nullable=True)  # Time of last retry attempt
    next_retry_time = Column(DateTime, nullable=True)  # Scheduled time for next retry
    last_failure = Column(DateTime, nullable=True)  # Time of last failure
    last_error = Column(Text, nullable=True)  # Last error message
    
    depends_on = Column(UUID, ForeignKey("tasks.id"), nullable=True)  # Task dependency
    timeout = Column(Integer, default=300)  # Task execution timeout in seconds
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    workflow = relationship("Workflow", back_populates="tasks")
    logs = relationship("TaskLog", back_populates="task")
    dependent_task = relationship("Task", remote_side=[id], backref="depending_tasks", uselist=False)

    def __repr__(self):
        return f"<Task {self.name} ({self.type})>"
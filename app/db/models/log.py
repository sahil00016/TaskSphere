import uuid
from datetime import datetime
from enum import Enum
import json

from sqlalchemy import Column, String, UUID, ForeignKey, DateTime, Text, Enum as SQLEnum, JSON, Integer
from sqlalchemy.orm import relationship

from app.db.session import Base


class LogStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    INFO = "info"
    WARNING = "warning"
    RUNNING = "running"
    QUEUED = "queued"
    SKIPPED = "skipped"


class BaseLog(Base):
    """Base class for all logs with common fields"""
    __abstract__ = True

    id = Column(UUID, primary_key=True, index=True, default=uuid.uuid4)
    timestamp = Column(DateTime, default=datetime.utcnow)
    status = Column(SQLEnum(LogStatus), nullable=False)
    message = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    details = Column(JSON, nullable=True)


class WorkflowLog(BaseLog):
    """Logs for workflow execution"""
    __tablename__ = "workflow_logs"

    workflow_id = Column(UUID, ForeignKey("workflows.id"), nullable=False, index=True)
    duration = Column(Integer, nullable=True)  # Duration in milliseconds
    trigger_type = Column(String, nullable=True)  # Manual, Scheduled, API, etc.
    triggered_by = Column(UUID, ForeignKey("users.id"), nullable=True)  # User who triggered the workflow
    
    # Relationships
    workflow = relationship("Workflow", back_populates="logs")
    user = relationship("User")
    task_logs = relationship("TaskLog", back_populates="workflow_log")

    def __repr__(self):
        return f"<WorkflowLog {self.id} ({self.status})>"
    
    @property
    def duration_formatted(self):
        """Return the duration in a human-readable format."""
        if not self.duration:
            return None
        
        # Convert milliseconds to seconds
        seconds = self.duration / 1000
        
        if seconds < 60:
            return f"{seconds:.2f} seconds"
        elif seconds < 3600:
            minutes = seconds / 60
            return f"{minutes:.2f} minutes"
        else:
            hours = seconds / 3600
            return f"{hours:.2f} hours"


class TaskLog(BaseLog):
    """Logs for task execution"""
    __tablename__ = "task_logs"

    task_id = Column(UUID, ForeignKey("tasks.id"), nullable=False, index=True)
    workflow_log_id = Column(UUID, ForeignKey("workflow_logs.id"), nullable=False)
    duration = Column(Integer, nullable=True)  # Duration in milliseconds
    task_output = Column(JSON, nullable=True)  # Output from the task execution
    
    # Relationships
    task = relationship("Task", back_populates="logs")
    workflow_log = relationship("WorkflowLog", back_populates="task_logs")

    def __repr__(self):
        return f"<TaskLog {self.id} ({self.status})>"
    
    @property
    def duration_formatted(self):
        """Return the duration in a human-readable format."""
        if not self.duration:
            return None
        
        # Convert milliseconds to seconds
        seconds = self.duration / 1000
        
        if seconds < 60:
            return f"{seconds:.2f} seconds"
        else:
            minutes = seconds / 60
            return f"{minutes:.2f} minutes"
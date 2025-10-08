import logging
from datetime import datetime
from typing import Optional, Dict, Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models.log import WorkflowLog, TaskLog, LogStatus
from app.db.models.task import Task
from app.db.session import SessionLocal

# Set up logging
logger = logging.getLogger(__name__)


def log_workflow_event(
    workflow_id: UUID,
    message: str,
    status: LogStatus = LogStatus.INFO,
    error_message: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
    trigger_type: Optional[str] = None,
    triggered_by: Optional[UUID] = None
) -> WorkflowLog:
    """
    Log a workflow event.
    """
    # Create database session
    db = SessionLocal()
    
    try:
        # Create log
        log = WorkflowLog(
            workflow_id=workflow_id,
            timestamp=datetime.utcnow(),
            status=status,
            message=message,
            error_message=error_message,
            details=details,
            trigger_type=trigger_type,
            triggered_by=triggered_by
        )
        
        # Save log to database
        db.add(log)
        db.commit()
        db.refresh(log)
        
        # Log to console as well
        if status == LogStatus.ERROR or status == LogStatus.FAILED:
            logger.error(f"Workflow {workflow_id}: {message}")
        else:
            logger.info(f"Workflow {workflow_id}: {message}")
        
        return log
    
    finally:
        db.close()


def log_task_event(
    task_id: UUID,
    workflow_log_id: Optional[UUID] = None,
    message: str = None,
    status: LogStatus = LogStatus.INFO,
    error_message: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
    duration: Optional[int] = None,
    task_output: Optional[Dict[str, Any]] = None
) -> TaskLog:
    """
    Log a task event.
    """
    # Create database session
    db = SessionLocal()
    
    try:
        # Get task to get workflow_id
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            logger.error(f"Task {task_id} not found")
            return None
        
        # Create log
        log = TaskLog(
            task_id=task_id,
            workflow_log_id=workflow_log_id,
            timestamp=datetime.utcnow(),
            status=status,
            message=message,
            error_message=error_message,
            details=details,
            duration=duration,
            task_output=task_output
        )
        
        # Save log to database
        db.add(log)
        db.commit()
        db.refresh(log)
        
        # Log to console as well
        if status == LogStatus.ERROR or status == LogStatus.FAILED:
            logger.error(f"Task {task_id}: {message}")
        else:
            logger.info(f"Task {task_id}: {message}")
        
        return log
    
    finally:
        db.close()
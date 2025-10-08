from typing import Any, Dict
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.celery_app import celery_app
from app.db.crud.factory import CRUDFactory
from app.db.crud import workflow as crud_workflow
from app.db.models.task import TaskStatus
from app.db.session import get_db
from app.schemas.user import User

# Get the appropriate task CRUD implementation
crud_task = CRUDFactory.get_task_crud()

router = APIRouter()


@router.post("/{workflow_id}/{task_id}/retry", response_model=Dict[str, Any])
def retry_task(
    *,
    db: Session = Depends(get_db),
    workflow_id: UUID,
    task_id: UUID,
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Manually retry a failed task.
    """
    # First check if the workflow exists and belongs to the user
    workflow = crud_workflow.get_by_user_and_id(
        db=db, user_id=current_user.id, workflow_id=workflow_id
    )
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )
    
    # Get the task
    task = crud_task.get_by_workflow_and_id(
        db=db, workflow_id=workflow_id, task_id=task_id
    )
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    
    # Check if task can be retried
    if task.status not in [TaskStatus.FAILED, TaskStatus.RETRY]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Task cannot be retried in current status: {task.status}",
        )
    
    # Update task status to RETRY
    task.status = TaskStatus.RETRY
    db.commit()
    
    # Schedule immediate retry using Celery
    celery_app.send_task(
        "worker.tasks.retry_task",
        args=[str(task_id)],
        queue="retry"
    )
    
    return {
        "task_id": str(task_id),
        "status": "retry_scheduled",
        "message": "Task retry has been scheduled"
    }


@router.get("/{workflow_id}/{task_id}/retry-history", response_model=Dict[str, Any])
def get_task_retry_history(
    *,
    db: Session = Depends(get_db),
    workflow_id: UUID,
    task_id: UUID,
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Get retry history for a task.
    """
    # First check if the workflow exists and belongs to the user
    workflow = crud_workflow.get_by_user_and_id(
        db=db, user_id=current_user.id, workflow_id=workflow_id
    )
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )
    
    # Get the task
    task = crud_task.get_by_workflow_and_id(
        db=db, workflow_id=workflow_id, task_id=task_id
    )
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    
    # Get task logs for retry history
    from app.db.crud.task_log import get_logs_by_task_id
    logs = get_logs_by_task_id(db=db, task_id=task_id)
    
    # Format and return retry history
    retry_logs = []
    for log in logs:
        if "retry" in log.message.lower() or log.status == TaskStatus.RETRY:
            retry_logs.append({
                "id": str(log.id),
                "timestamp": log.timestamp,
                "status": log.status,
                "message": log.message,
                "details": log.details
            })
    
    return {
        "task_id": str(task_id),
        "workflow_id": str(workflow_id),
        "current_status": task.status,
        "retries": task.retries,
        "max_retries": task.max_retries,
        "retry_strategy": task.retry_strategy,
        "last_attempt_time": task.last_attempt_time,
        "next_retry_time": task.next_retry_time,
        "retry_history": retry_logs
    }
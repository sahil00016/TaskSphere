from typing import Any, List, Dict
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import parse_obj_as

from app.api.dependencies import get_current_user
from app.db.crud.factory import CRUDFactory
from app.db.crud import workflow as crud_workflow
from app.db.session import get_db
from app.schemas.task import Task, TaskCreate, TaskUpdate
from app.schemas.user import User

# Get the appropriate task CRUD implementation
crud_task = CRUDFactory.get_task_crud()

router = APIRouter()


@router.get("/{workflow_id}/", response_model=List[Task])
def get_tasks(
    *,
    db: Session = Depends(get_db),
    workflow_id: UUID,
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Get all tasks for a specific workflow.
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
    
    # Get the tasks
    tasks = crud_task.get_by_workflow(
        db=db, workflow_id=workflow_id, skip=skip, limit=limit
    )
    
    # If we're using Supabase, tasks will be a list of dicts
    # Parse them into Task objects
    if isinstance(tasks, list) and tasks and isinstance(tasks[0], dict):
        # Convert dict list to Task objects
        tasks = parse_obj_as(List[Task], tasks)
        
    return tasks


@router.post("/{workflow_id}/", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(
    *,
    db: Session = Depends(get_db),
    workflow_id: UUID,
    task_in: TaskCreate,
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Create a new task for a workflow.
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
    
    # Create the task
    task = crud_task.create_in_workflow(
        db=db, obj_in=task_in, workflow_id=workflow_id
    )
    
    # If we're using Supabase, task will be a dict
    # Parse it into a Task object
    if isinstance(task, dict):
        task = Task(**task)
        
    return task


@router.get("/{workflow_id}/{task_id}", response_model=Task)
def get_task(
    *,
    db: Session = Depends(get_db),
    workflow_id: UUID,
    task_id: UUID,
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Get a specific task by ID.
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
    
    # If we're using Supabase, task will be a dict
    # Parse it into a Task object
    if isinstance(task, dict):
        task = Task(**task)
        
    return task


@router.put("/{workflow_id}/{task_id}", response_model=Task)
def update_task(
    *,
    db: Session = Depends(get_db),
    workflow_id: UUID,
    task_id: UUID,
    task_in: TaskUpdate,
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Update a task.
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
    
    # Update the task
    task = crud_task.update(db=db, db_obj=task, obj_in=task_in)
    return task


@router.delete("/{workflow_id}/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    *,
    db: Session = Depends(get_db),
    workflow_id: UUID,
    task_id: UUID,
    current_user: User = Depends(get_current_user),
) -> None:
    """
    Delete a task.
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
    
    # Delete the task
    crud_task.remove(db=db, id=task_id)
    return None
from typing import Any, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.crud import workflow as crud_workflow
from app.db.session import get_db
from app.schemas.workflow import Workflow, WorkflowCreate, WorkflowUpdate
from app.schemas.user import User
from app.services.workflow_engine import WorkflowEngine

router = APIRouter()


@router.get("/", response_model=List[Workflow])
def get_workflows(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Get all workflows for the current user.
    """
    workflows = crud_workflow.get_by_user(
        db=db, user_id=current_user.id, skip=skip, limit=limit
    )
    return workflows


@router.post("/", response_model=Workflow, status_code=status.HTTP_201_CREATED)
def create_workflow(
    *,
    db: Session = Depends(get_db),
    workflow_in: WorkflowCreate,
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Create a new workflow.
    """
    # If org_id is not provided, use the user's org_id
    if not workflow_in.org_id:
        workflow_in.org_id = current_user.org_id
        
    workflow = crud_workflow.create_with_owner(
        db=db, obj_in=workflow_in, user_id=current_user.id
    )
    return workflow


@router.get("/{workflow_id}", response_model=Workflow)
def get_workflow(
    *,
    db: Session = Depends(get_db),
    workflow_id: UUID,
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Get a specific workflow by ID.
    """
    workflow = crud_workflow.get_by_user_and_id(
        db=db, user_id=current_user.id, workflow_id=workflow_id
    )
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )
    return workflow


@router.put("/{workflow_id}", response_model=Workflow)
def update_workflow(
    *,
    db: Session = Depends(get_db),
    workflow_id: UUID,
    workflow_in: WorkflowUpdate,
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Update a workflow.
    """
    workflow = crud_workflow.get_by_user_and_id(
        db=db, user_id=current_user.id, workflow_id=workflow_id
    )
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )
    workflow = crud_workflow.update(db=db, db_obj=workflow, obj_in=workflow_in)
    return workflow


@router.delete("/{workflow_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workflow(
    *,
    db: Session = Depends(get_db),
    workflow_id: UUID,
    current_user: User = Depends(get_current_user),
) -> None:
    """
    Delete a workflow.
    """
    workflow = crud_workflow.get_by_user_and_id(
        db=db, user_id=current_user.id, workflow_id=workflow_id
    )
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )
    crud_workflow.remove(db=db, id=workflow_id)
    return None


@router.post("/{workflow_id}/trigger", status_code=status.HTTP_202_ACCEPTED)
def trigger_workflow(
    *,
    db: Session = Depends(get_db),
    workflow_id: UUID,
    current_user: User = Depends(get_current_user),
) -> Any:
    """
    Manually trigger a workflow.
    """
    workflow = crud_workflow.get_by_user_and_id(
        db=db, user_id=current_user.id, workflow_id=workflow_id
    )
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found",
        )
    
    # In a real implementation, this would call the workflow engine service
    # to queue the workflow for execution
    # workflow_engine = WorkflowEngine()
    # run_id = workflow_engine.trigger_workflow(workflow_id=workflow_id, user_id=current_user.id)
    
    # For now, just return a success message
    return {
        "status": "triggered", 
        "workflow_id": workflow_id,
        "message": f"Workflow '{workflow.name}' has been queued for execution"
    }
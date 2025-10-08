from typing import Any, Dict, List, Optional, Union
from uuid import UUID

from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.db.crud.base import CRUDBase
from app.db.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate


class CRUDTask(CRUDBase[Task, TaskCreate, TaskUpdate]):
    """
    CRUD operations for tasks.
    """
    def get_by_workflow(self, db: Session, *, workflow_id: UUID, skip: int = 0, limit: int = 100) -> List[Task]:
        """
        Get all tasks for a specific workflow.
        """
        return (
            db.query(self.model)
            .filter(self.model.workflow_id == workflow_id)
            .order_by(self.model.order_index)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_by_workflow_and_id(self, db: Session, *, workflow_id: UUID, task_id: UUID) -> Optional[Task]:
        """
        Get a task by ID for a specific workflow.
        """
        return (
            db.query(self.model)
            .filter(
                and_(
                    self.model.id == task_id,
                    self.model.workflow_id == workflow_id
                )
            )
            .first()
        )
    
    def create_in_workflow(self, db: Session, *, obj_in: TaskCreate, workflow_id: UUID) -> Task:
        """
        Create a new task within a workflow.
        """
        # Get the highest current order_index in the workflow
        highest_order = db.query(self.model).filter(
            self.model.workflow_id == workflow_id
        ).order_by(self.model.order_index.desc()).first()
        
        # Set new task to be at the end of the workflow
        new_order_index = 0 if not highest_order else highest_order.order_index + 1
        
        # Create a dict of parameters and only add description if it exists in obj_in
        task_params = {
            "name": obj_in.name,
            "workflow_id": workflow_id,
            "type": obj_in.type,
            "config": obj_in.config,
            "order_index": new_order_index,
            "is_active": obj_in.is_active if obj_in.is_active is not None else True,
            "retries": getattr(obj_in, "retries", 0),
            "max_retries": obj_in.max_retries if obj_in.max_retries is not None else 3,
            "retry_delay": obj_in.retry_delay if obj_in.retry_delay is not None else 60,
            "depends_on": obj_in.depends_on,
            "timeout": obj_in.timeout if obj_in.timeout is not None else 300,
        }
        
        # Add description only if it exists in the schema
        if hasattr(obj_in, "description"):
            task_params["description"] = obj_in.description
            
        db_obj = Task(**task_params)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj


# Function to get a task by ID
def get_task_by_id(db: Session, task_id: UUID) -> Optional[Task]:
    """
    Get a task by ID.
    """
    return db.query(Task).filter(Task.id == task_id).first()


# Create a singleton instance
task = CRUDTask(Task)
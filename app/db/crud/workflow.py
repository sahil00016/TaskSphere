from typing import Any, Dict, List, Optional, Union
from uuid import UUID

from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.db.crud.base import CRUDBase
from app.db.models.workflow import Workflow
from app.schemas.workflow import WorkflowCreate, WorkflowUpdate


class CRUDWorkflow(CRUDBase[Workflow, WorkflowCreate, WorkflowUpdate]):
    """
    CRUD operations for workflows.
    """
    def get_by_user(self, db: Session, *, user_id: UUID, skip: int = 0, limit: int = 100) -> List[Workflow]:
        """
        Get all workflows for a specific user.
        """
        return (
            db.query(self.model)
            .filter(self.model.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_by_org(self, db: Session, *, org_id: UUID, skip: int = 0, limit: int = 100) -> List[Workflow]:
        """
        Get all workflows for a specific organization.
        """
        return (
            db.query(self.model)
            .filter(self.model.org_id == org_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_by_user_and_id(self, db: Session, *, user_id: UUID, workflow_id: UUID) -> Optional[Workflow]:
        """
        Get a workflow by ID for a specific user.
        """
        return (
            db.query(self.model)
            .filter(
                and_(
                    self.model.id == workflow_id,
                    self.model.user_id == user_id
                )
            )
            .first()
        )
    
    def create_with_owner(self, db: Session, *, obj_in: WorkflowCreate, user_id: UUID) -> Workflow:
        """
        Create a new workflow with the owner user ID.
        """
        db_obj = Workflow(
            name=obj_in.name,
            description=obj_in.description,
            schedule=obj_in.schedule,
            is_active=obj_in.is_active,
            user_id=user_id,
            org_id=obj_in.org_id,
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj


# Create a singleton instance
workflow = CRUDWorkflow(Workflow)
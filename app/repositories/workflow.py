from typing import List, Optional
from uuid import UUID

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.workflow import Workflow
from app.repositories.base import BaseRepository
from app.schemas.workflow import WorkflowCreate, WorkflowUpdate


class WorkflowRepository(BaseRepository[Workflow, WorkflowCreate, WorkflowUpdate]):
    """CRUD repository for workflows"""
    
    def __init__(self):
        super().__init__(Workflow)
    
    async def get_by_org(
        self, db: AsyncSession, *, org_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Workflow]:
        """
        Get workflows by organization
        
        Args:
            db: Database session
            org_id: Organization ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of workflow instances
        """
        result = await db.execute(
            select(Workflow)
            .where(Workflow.org_id == org_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_by_user(
        self, db: AsyncSession, *, user_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Workflow]:
        """
        Get workflows by user
        
        Args:
            db: Database session
            user_id: User ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of workflow instances
        """
        result = await db.execute(
            select(Workflow)
            .where(Workflow.user_id == user_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_active_workflows(
        self, db: AsyncSession, *, org_id: Optional[UUID] = None, skip: int = 0, limit: int = 100
    ) -> List[Workflow]:
        """
        Get active workflows, optionally filtered by organization
        
        Args:
            db: Database session
            org_id: Optional organization ID filter
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of active workflow instances
        """
        query = select(Workflow).where(Workflow.is_active == True)
        if org_id:
            query = query.where(Workflow.org_id == org_id)
        
        result = await db.execute(query.offset(skip).limit(limit))
        return result.scalars().all()
    
    async def get_scheduled_workflows(self, db: AsyncSession) -> List[Workflow]:
        """
        Get all active workflows with schedules
        
        Args:
            db: Database session
            
        Returns:
            List of scheduled workflow instances
        """
        result = await db.execute(
            select(Workflow)
            .where(and_(
                Workflow.is_active == True,
                Workflow.schedule != None
            ))
        )
        return result.scalars().all()
    
    async def count_by_org(self, db: AsyncSession, *, org_id: UUID) -> int:
        """
        Count workflows by organization
        
        Args:
            db: Database session
            org_id: Organization ID
            
        Returns:
            Number of workflows for the organization
        """
        result = await db.execute(
            select(Workflow.id)
            .where(Workflow.org_id == org_id)
            .count()
        )
        return result.scalar()


# Create a singleton instance
workflow_repository = WorkflowRepository()
from typing import List, Optional, Dict, Any
from uuid import UUID

from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import func

from app.db.models.task import Task, TaskStatus, TaskType
from app.repositories.base import BaseRepository
from app.schemas.task import TaskCreate, TaskUpdate


class TaskRepository(BaseRepository[Task, TaskCreate, TaskUpdate]):
    """CRUD repository for tasks"""
    
    def __init__(self):
        super().__init__(Task)
    
    async def get_by_workflow(
        self, db: AsyncSession, *, workflow_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[Task]:
        """
        Get tasks by workflow
        
        Args:
            db: Database session
            workflow_id: Workflow ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of task instances ordered by order_index
        """
        result = await db.execute(
            select(Task)
            .where(Task.workflow_id == workflow_id)
            .order_by(Task.order_index)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_by_status(
        self, db: AsyncSession, *, status: TaskStatus, skip: int = 0, limit: int = 100
    ) -> List[Task]:
        """
        Get tasks by status
        
        Args:
            db: Database session
            status: Task status
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of task instances with the given status
        """
        result = await db.execute(
            select(Task)
            .where(Task.status == status)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_by_type(
        self, db: AsyncSession, *, task_type: TaskType, skip: int = 0, limit: int = 100
    ) -> List[Task]:
        """
        Get tasks by type
        
        Args:
            db: Database session
            task_type: Task type
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of task instances with the given type
        """
        result = await db.execute(
            select(Task)
            .where(Task.type == task_type)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_pending_tasks(
        self, db: AsyncSession, *, workflow_id: Optional[UUID] = None
    ) -> List[Task]:
        """
        Get pending tasks, optionally filtered by workflow
        
        Args:
            db: Database session
            workflow_id: Optional workflow ID filter
            
        Returns:
            List of pending task instances
        """
        query = select(Task).where(Task.status == TaskStatus.PENDING)
        if workflow_id:
            query = query.where(Task.workflow_id == workflow_id)
        
        result = await db.execute(query.order_by(Task.order_index))
        return result.scalars().all()
    
    async def get_failed_tasks(
        self, db: AsyncSession, *, workflow_id: Optional[UUID] = None
    ) -> List[Task]:
        """
        Get failed tasks, optionally filtered by workflow
        
        Args:
            db: Database session
            workflow_id: Optional workflow ID filter
            
        Returns:
            List of failed task instances
        """
        query = select(Task).where(Task.status == TaskStatus.FAILED)
        if workflow_id:
            query = query.where(Task.workflow_id == workflow_id)
        
        result = await db.execute(query.order_by(Task.updated_at.desc()))
        return result.scalars().all()
    
    async def count_by_workflow(self, db: AsyncSession, *, workflow_id: UUID) -> int:
        """
        Count tasks by workflow
        
        Args:
            db: Database session
            workflow_id: Workflow ID
            
        Returns:
            Number of tasks for the workflow
        """
        result = await db.execute(
            select(func.count(Task.id))
            .where(Task.workflow_id == workflow_id)
        )
        return result.scalar()
    
    async def update_status(
        self, db: AsyncSession, *, task_id: UUID, status: TaskStatus
    ) -> Optional[Task]:
        """
        Update a task's status
        
        Args:
            db: Database session
            task_id: Task ID
            status: New status
            
        Returns:
            Updated task instance or None if not found
        """
        task = await self.get(db, id=task_id)
        if not task:
            return None
        
        task.status = status
        db.add(task)
        await db.commit()
        await db.refresh(task)
        return task
    
    async def increment_retry(self, db: AsyncSession, *, task_id: UUID) -> Optional[Task]:
        """
        Increment a task's retry count
        
        Args:
            db: Database session
            task_id: Task ID
            
        Returns:
            Updated task instance or None if not found
        """
        task = await self.get(db, id=task_id)
        if not task:
            return None
        
        task.retries += 1
        db.add(task)
        await db.commit()
        await db.refresh(task)
        return task


# Create a singleton instance
task_repository = TaskRepository()
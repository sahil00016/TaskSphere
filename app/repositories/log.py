from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime, timedelta

from sqlalchemy import select, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.log import WorkflowLog, TaskLog, LogStatus
from app.repositories.base import BaseRepository
from app.schemas.log import WorkflowLogCreate, WorkflowLogUpdate, TaskLogCreate, TaskLogUpdate


class WorkflowLogRepository(BaseRepository[WorkflowLog, WorkflowLogCreate, WorkflowLogUpdate]):
    """CRUD repository for workflow logs"""
    
    def __init__(self):
        super().__init__(WorkflowLog)
    
    async def get_by_workflow(
        self, db: AsyncSession, *, workflow_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[WorkflowLog]:
        """
        Get logs by workflow
        
        Args:
            db: Database session
            workflow_id: Workflow ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of workflow log instances ordered by timestamp desc
        """
        result = await db.execute(
            select(WorkflowLog)
            .where(WorkflowLog.workflow_id == workflow_id)
            .order_by(desc(WorkflowLog.timestamp))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_by_status(
        self, db: AsyncSession, *, status: LogStatus, skip: int = 0, limit: int = 100
    ) -> List[WorkflowLog]:
        """
        Get logs by status
        
        Args:
            db: Database session
            status: Log status
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of workflow log instances with the given status
        """
        result = await db.execute(
            select(WorkflowLog)
            .where(WorkflowLog.status == status)
            .order_by(desc(WorkflowLog.timestamp))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_recent_logs(
        self, db: AsyncSession, *, days: int = 7, skip: int = 0, limit: int = 100
    ) -> List[WorkflowLog]:
        """
        Get recent logs from the past number of days
        
        Args:
            db: Database session
            days: Number of days to look back
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of recent workflow log instances
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        result = await db.execute(
            select(WorkflowLog)
            .where(WorkflowLog.timestamp >= cutoff_date)
            .order_by(desc(WorkflowLog.timestamp))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_errors(
        self, db: AsyncSession, *, workflow_id: Optional[UUID] = None, skip: int = 0, limit: int = 100
    ) -> List[WorkflowLog]:
        """
        Get error logs, optionally filtered by workflow
        
        Args:
            db: Database session
            workflow_id: Optional workflow ID filter
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of error workflow log instances
        """
        query = select(WorkflowLog).where(WorkflowLog.status == LogStatus.FAILED)
        if workflow_id:
            query = query.where(WorkflowLog.workflow_id == workflow_id)
        
        result = await db.execute(
            query
            .order_by(desc(WorkflowLog.timestamp))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()


class TaskLogRepository(BaseRepository[TaskLog, TaskLogCreate, TaskLogUpdate]):
    """CRUD repository for task logs"""
    
    def __init__(self):
        super().__init__(TaskLog)
    
    async def get_by_task(
        self, db: AsyncSession, *, task_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[TaskLog]:
        """
        Get logs by task
        
        Args:
            db: Database session
            task_id: Task ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of task log instances ordered by timestamp desc
        """
        result = await db.execute(
            select(TaskLog)
            .where(TaskLog.task_id == task_id)
            .order_by(desc(TaskLog.timestamp))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_by_workflow_log(
        self, db: AsyncSession, *, workflow_log_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[TaskLog]:
        """
        Get logs by workflow log
        
        Args:
            db: Database session
            workflow_log_id: Workflow log ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of task log instances ordered by timestamp desc
        """
        result = await db.execute(
            select(TaskLog)
            .where(TaskLog.workflow_log_id == workflow_log_id)
            .order_by(desc(TaskLog.timestamp))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_by_status(
        self, db: AsyncSession, *, status: LogStatus, skip: int = 0, limit: int = 100
    ) -> List[TaskLog]:
        """
        Get logs by status
        
        Args:
            db: Database session
            status: Log status
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of task log instances with the given status
        """
        result = await db.execute(
            select(TaskLog)
            .where(TaskLog.status == status)
            .order_by(desc(TaskLog.timestamp))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_recent_logs(
        self, db: AsyncSession, *, days: int = 7, skip: int = 0, limit: int = 100
    ) -> List[TaskLog]:
        """
        Get recent logs from the past number of days
        
        Args:
            db: Database session
            days: Number of days to look back
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of recent task log instances
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        result = await db.execute(
            select(TaskLog)
            .where(TaskLog.timestamp >= cutoff_date)
            .order_by(desc(TaskLog.timestamp))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()


# Create singleton instances
workflow_log_repository = WorkflowLogRepository()
task_log_repository = TaskLogRepository()
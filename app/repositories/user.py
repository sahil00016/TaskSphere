from typing import List, Optional
from uuid import UUID

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.user import User
from app.repositories.base import BaseRepository
from app.schemas.user import UserCreate, UserUpdate


class UserRepository(BaseRepository[User, UserCreate, UserUpdate]):
    """CRUD repository for users"""
    
    def __init__(self):
        super().__init__(User)
    
    async def get_by_email(self, db: AsyncSession, *, email: str) -> Optional[User]:
        """
        Get a user by email
        
        Args:
            db: Database session
            email: User's email address
            
        Returns:
            User instance or None if not found
        """
        result = await db.execute(select(User).where(User.email == email))
        return result.scalars().first()
    
    async def get_by_org(self, db: AsyncSession, *, org_id: UUID, skip: int = 0, limit: int = 100) -> List[User]:
        """
        Get users by organization
        
        Args:
            db: Database session
            org_id: Organization ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of user instances
        """
        result = await db.execute(
            select(User)
            .where(User.org_id == org_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_admins(self, db: AsyncSession, *, org_id: Optional[UUID] = None) -> List[User]:
        """
        Get admin users, optionally filtered by organization
        
        Args:
            db: Database session
            org_id: Optional organization ID filter
            
        Returns:
            List of admin user instances
        """
        query = select(User).where(User.is_admin == True)
        if org_id:
            query = query.where(User.org_id == org_id)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    async def authenticate(self, db: AsyncSession, *, email: str, password: str) -> Optional[User]:
        """
        Authenticate a user
        
        Args:
            db: Database session
            email: User's email
            password: Plain text password
            
        Returns:
            User instance if authentication successful, None otherwise
        """
        user = await self.get_by_email(db, email=email)
        if not user:
            return None
        
        # Password verification should be done in the service layer
        # This is just a placeholder
        return user
        
    async def is_active(self, user: User) -> bool:
        """
        Check if user is active
        
        Args:
            user: User instance
            
        Returns:
            True if user is active, False otherwise
        """
        return user.is_active
    
    async def is_admin(self, user: User) -> bool:
        """
        Check if user is admin
        
        Args:
            user: User instance
            
        Returns:
            True if user is admin, False otherwise
        """
        return user.is_admin


# Create a singleton instance
user_repository = UserRepository()
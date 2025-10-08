from typing import List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.organization import Organization
from app.repositories.base import BaseRepository
from app.schemas.organization import OrganizationCreate, OrganizationUpdate


class OrganizationRepository(BaseRepository[Organization, OrganizationCreate, OrganizationUpdate]):
    """CRUD repository for organizations"""
    
    def __init__(self):
        super().__init__(Organization)
    
    async def get_by_slug(self, db: AsyncSession, *, slug: str) -> Optional[Organization]:
        """
        Get an organization by slug
        
        Args:
            db: Database session
            slug: Organization slug
            
        Returns:
            Organization instance or None if not found
        """
        result = await db.execute(select(Organization).where(Organization.slug == slug))
        return result.scalars().first()
    
    async def get_active_organizations(
        self, db: AsyncSession, *, skip: int = 0, limit: int = 100
    ) -> List[Organization]:
        """
        Get active organizations
        
        Args:
            db: Database session
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            List of active organization instances
        """
        result = await db.execute(
            select(Organization)
            .where(Organization.is_active == True)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def create_with_owner(
        self, db: AsyncSession, *, obj_in: OrganizationCreate, owner_id: UUID
    ) -> Organization:
        """
        Create a new organization and set the creator as the first admin user
        
        Args:
            db: Database session
            obj_in: Organization creation schema
            owner_id: ID of the user who's creating the organization
            
        Returns:
            Created organization instance
        """
        # Create organization first
        db_obj = await self.create(db, obj_in=obj_in)
        
        # Update the owner's organization ID (this should be handled by the service layer)
        # This is just a placeholder
        
        return db_obj


# Create a singleton instance
organization_repository = OrganizationRepository()
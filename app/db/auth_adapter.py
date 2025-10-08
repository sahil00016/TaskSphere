"""
Authentication adapter for SQLAlchemy and Supabase.
"""
import os
from typing import Any, Dict, Optional, Union
from uuid import UUID

from sqlalchemy.orm import Session

from app.db.crud.user import user as crud_user
from app.db.crud.user_supabase import user_supabase
from app.schemas.user import UserCreate, UserUpdate, User

# Determine which backend to use
USE_SUPABASE = os.environ.get("USE_SUPABASE", "").lower() == "true"
# If we're using SQLite for tests, always use the SQLAlchemy backend
USE_SQLITE_FOR_TESTS = os.environ.get("USE_SQLITE_FOR_TESTS", "").lower() == "true"

# When in test mode with SQLite, always use SQLAlchemy regardless of USE_SUPABASE
if USE_SQLITE_FOR_TESTS:
    USE_SUPABASE = False


class AuthAdapter:
    """
    Authentication adapter for SQLAlchemy and Supabase.
    """
    
    def get_by_email(self, db: Optional[Session], *, email: str) -> Optional[Union[Dict[str, Any], User]]:
        """
        Get a user by email.
        """
        if USE_SUPABASE:
            return user_supabase.get_by_email(db, email=email)
        else:
            return crud_user.get_by_email(db, email=email)

    def create(self, db: Optional[Session], *, obj_in: UserCreate) -> Union[Dict[str, Any], User]:
        """
        Create a new user.
        """
        if USE_SUPABASE:
            return user_supabase.create(db, obj_in=obj_in)
        else:
            return crud_user.create(db, obj_in=obj_in)

    def update(self, db: Optional[Session], *, db_obj: Union[Dict[str, Any], User], obj_in: Union[UserUpdate, Dict[str, Any]]) -> Union[Dict[str, Any], User]:
        """
        Update a user.
        """
        if USE_SUPABASE:
            return user_supabase.update(db, db_obj=db_obj, obj_in=obj_in)
        else:
            return crud_user.update(db, db_obj=db_obj, obj_in=obj_in)

    def authenticate(self, db: Optional[Session], *, email: str, password: str) -> Optional[Union[Dict[str, Any], User]]:
        """
        Authenticate a user.
        """
        if USE_SUPABASE:
            return user_supabase.authenticate(db, email=email, password=password)
        else:
            return crud_user.authenticate(db, email=email, password=password)

    def is_active(self, user: Union[Dict[str, Any], User]) -> bool:
        """
        Check if a user is active.
        """
        if USE_SUPABASE:
            return user_supabase.is_active(user)
        else:
            return crud_user.is_active(user)

    def get(self, db: Optional[Session], *, id: UUID) -> Optional[Union[Dict[str, Any], User]]:
        """
        Get a user by ID.
        """
        if USE_SUPABASE:
            return user_supabase.get(db, id=id)
        else:
            return crud_user.get(db, id=id)

    def get_multi(self, db: Optional[Session], *, skip: int = 0, limit: int = 100) -> list[Union[Dict[str, Any], User]]:
        """
        Get multiple users.
        """
        if USE_SUPABASE:
            return user_supabase.get_multi(db, skip=skip, limit=limit)
        else:
            return crud_user.get_multi(db, skip=skip, limit=limit)

    def remove(self, db: Optional[Session], *, id: UUID) -> bool:
        """
        Remove a user.
        """
        if USE_SUPABASE:
            return user_supabase.remove(db, id=id)
        else:
            return crud_user.remove(db, id=id)


# Create a singleton instance
auth = AuthAdapter()
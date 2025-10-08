"""
CRUD operations for users using Supabase adapter.
"""

from typing import Any, Dict, Optional, Union
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.security import get_password_hash, verify_password
from app.db.supabase_adapter import DatabaseAdapter
from app.db.models.user import User
from app.schemas.user import UserCreate, UserUpdate


class CRUDUserSupabase:
    """
    CRUD operations for users using Supabase adapter.
    """
    def __init__(self):
        self.table_name = "users"

    def get_by_email(self, db: Optional[Session], *, email: str) -> Optional[Dict[str, Any]]:
        """
        Get a user by email.
        """
        adapter = DatabaseAdapter(db)
        users = adapter.list_items(
            table=self.table_name,
            filters={"email": email},
            limit=1
        )
        return users[0] if users else None

    def create(self, db: Optional[Session], *, obj_in: UserCreate) -> Dict[str, Any]:
        """
        Create a new user.
        """
        adapter = DatabaseAdapter(db)
        
        # Convert Pydantic model to dict
        user_data = obj_in.model_dump(exclude={"password"})
        
        # Add password hash
        user_data["password_hash"] = get_password_hash(obj_in.password)
        
        # Create the user
        created_user = adapter.create_item(self.table_name, user_data)
        return created_user

    def update(self, db: Optional[Session], *, db_obj: Dict[str, Any], obj_in: Union[UserUpdate, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Update a user.
        """
        adapter = DatabaseAdapter(db)
        
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_unset=True)
            
        if update_data.get("password"):
            hashed_password = get_password_hash(update_data["password"])
            del update_data["password"]
            update_data["password_hash"] = hashed_password
            
        user_id = db_obj.get("id")
        if not user_id:
            raise ValueError("User has no ID")
            
        return adapter.update_item(self.table_name, user_id, update_data)

    def authenticate(self, db: Optional[Session], *, email: str, password: str) -> Optional[Dict[str, Any]]:
        """
        Authenticate a user.
        """
        user = self.get_by_email(db, email=email)
        if not user:
            return None
        if not verify_password(password, user.get("password_hash", "")):
            return None
        return user

    def is_active(self, user: Dict[str, Any]) -> bool:
        """
        Check if a user is active.
        """
        # In the future, add an 'is_active' field to User model
        return True

    def get(self, db: Optional[Session], *, id: UUID) -> Optional[Dict[str, Any]]:
        """
        Get a user by ID.
        """
        adapter = DatabaseAdapter(db)
        return adapter.get_item(self.table_name, str(id))

    def get_multi(self, db: Optional[Session], *, skip: int = 0, limit: int = 100) -> list[Dict[str, Any]]:
        """
        Get multiple users.
        """
        adapter = DatabaseAdapter(db)
        users = adapter.list_items(self.table_name, limit=limit)
        if skip > 0:
            users = users[skip:]
        return users

    def remove(self, db: Optional[Session], *, id: UUID) -> bool:
        """
        Remove a user.
        """
        adapter = DatabaseAdapter(db)
        return adapter.delete_item(self.table_name, str(id))


# Create a singleton instance
user_supabase = CRUDUserSupabase()
"""
CRUD factory to switch between SQLAlchemy and Supabase implementations.
"""

import os
from enum import Enum
from typing import Any, Dict, List, Optional, Union, Type, TypeVar, Generic

from app.db.crud.task import task as sqlalchemy_task
from app.db.crud.task_supabase import task_supabase

# Connection mode
class ConnectionMode(Enum):
    SQLALCHEMY = "sqlalchemy"
    SUPABASE_API = "supabase_api"

# Get the connection mode from environment variables
CONNECTION_MODE = os.getenv("CONNECTION_MODE", "sqlalchemy").lower()
USE_SUPABASE = os.environ.get("USE_SUPABASE", "").lower() == "true"
USE_SQLITE_FOR_TESTS = os.environ.get("USE_SQLITE_FOR_TESTS", "").lower() == "true"

# When using SQLite for tests, always use SQLAlchemy
if USE_SQLITE_FOR_TESTS:
    CURRENT_MODE = ConnectionMode.SQLALCHEMY
# Otherwise, use the specified connection mode or check USE_SUPABASE
elif CONNECTION_MODE == "supabase_api" or USE_SUPABASE:
    CURRENT_MODE = ConnectionMode.SUPABASE_API
else:
    CURRENT_MODE = ConnectionMode.SQLALCHEMY

class CRUDFactory:
    """
    Factory for CRUD operations to switch between SQLAlchemy and Supabase.
    """
    
    @staticmethod
    def get_task_crud():
        """
        Get the appropriate task CRUD implementation.
        """
        if CURRENT_MODE == ConnectionMode.SUPABASE_API:
            return task_supabase
        return sqlalchemy_task
        
    @staticmethod
    def set_mode(mode: ConnectionMode):
        """
        Set the connection mode.
        """
        global CURRENT_MODE
        CURRENT_MODE = mode
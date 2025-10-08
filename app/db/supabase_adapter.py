"""
Supabase Database Adapter for TaskSphere

This module provides an adapter interface to work with either:
1. Direct SQLAlchemy connection to PostgreSQL
2. Supabase REST API client

By using this adapter, the rest of the application can work with either
connection method without changing its code.
"""

import os
import json
from typing import Optional, List, Dict, Any, Union
from enum import Enum
import uuid

from sqlalchemy.orm import Session
from supabase import create_client, Client

# Supabase connection details
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://ymuipfjtursvzmwyyscx.supabase.co")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InltdWlwZmp0dXJzdnptd3l5c2N4Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTk4MTY5NTcsImV4cCI6MjA3NTM5Mjk1N30.KIM_RQa8X8PRjjHXlAMPNqeqdPcPcJA12ZpnWQ0ckdM")

# Connection mode
class ConnectionMode(Enum):
    SQLALCHEMY = "sqlalchemy"
    SUPABASE_API = "supabase_api"

# Use Supabase API by default, can be overridden with environment variable
CONNECTION_MODE = os.getenv("CONNECTION_MODE", "supabase_api")
if CONNECTION_MODE.lower() == "sqlalchemy":
    MODE = ConnectionMode.SQLALCHEMY
else:
    MODE = ConnectionMode.SUPABASE_API


class DatabaseAdapter:
    """
    Adapter class for database operations that works with either
    SQLAlchemy or Supabase REST API
    """
    
    def __init__(self, db: Optional[Session] = None):
        """
        Initialize the adapter with either a SQLAlchemy session or Supabase client
        
        Args:
            db: SQLAlchemy session (only used if MODE is SQLALCHEMY)
        """
        self.db = db
        self.mode = MODE
        
        # Initialize Supabase client if using API mode
        if self.mode == ConnectionMode.SUPABASE_API:
            self.supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        else:
            self.supabase = None
    
    def create_item(self, table: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new item in the specified table
        
        Args:
            table: Name of the table
            data: Dictionary of column names and values
            
        Returns:
            The created item
        """
        if self.mode == ConnectionMode.SQLALCHEMY:
            # SQLAlchemy implementation would go here
            # This is placeholder code and would need to be implemented
            # based on your SQLAlchemy models
            if not self.db:
                raise ValueError("SQLAlchemy session not provided")
            
            # Example implementation (needs to be adapted to your models)
            model_class = self._get_model_class(table)
            item = model_class(**data)
            self.db.add(item)
            self.db.commit()
            self.db.refresh(item)
            return item.to_dict()
        else:
            # Supabase implementation
            
            # First, get the table schema to ensure we only include valid fields
            table_schema = {}
            try:
                # Get the first item to check the schema
                first_item = self.supabase.table(table).select("*").limit(1).execute()
                if first_item.data:
                    # Use the first item's keys as the schema
                    table_schema = {key: True for key in first_item.data[0].keys()}
                else:
                    # Predefined schemas if table is empty
                    if table == "workflows":
                        table_schema = {
                            "id": True, "name": True, "description": True, 
                            "user_id": True, "org_id": True, "is_active": True,
                            "created_at": True, "updated_at": True
                        }
                    elif table == "tasks":
                        table_schema = {
                            "id": True, "name": True, "description": True, 
                            "workflow_id": True, "type": True, "config": True, 
                            "order_index": True, "is_active": True,
                            "created_at": True, "updated_at": True
                        }
            except Exception as e:
                print(f"Warning: Could not get schema for {table}: {e}")
            
            # Filter data to only include fields in the schema
            filtered_data = {}
            for key, value in data.items():
                if not table_schema or key in table_schema:
                    filtered_data[key] = value
                else:
                    print(f"Warning: Dropping field '{key}' from {table} as it's not in schema")
            
            # Create the item with filtered data
            result = self.supabase.table(table).insert(filtered_data).execute()
            if result.data:
                return result.data[0]
            else:
                raise ValueError(f"Failed to create item in {table}")
    
    def get_item(self, table: str, item_id: Union[str, int]) -> Optional[Dict[str, Any]]:
        """
        Get an item by ID
        
        Args:
            table: Name of the table
            item_id: ID of the item
            
        Returns:
            The item or None if not found
        """
        if self.mode == ConnectionMode.SQLALCHEMY:
            # SQLAlchemy implementation would go here
            if not self.db:
                raise ValueError("SQLAlchemy session not provided")
            
            # Example implementation (needs to be adapted to your models)
            model_class = self._get_model_class(table)
            item = self.db.query(model_class).filter(model_class.id == item_id).first()
            return item.to_dict() if item else None
        else:
            # Supabase implementation
            result = self.supabase.table(table).select("*").eq("id", item_id).execute()
            return result.data[0] if result.data else None
    
    def update_item(self, table: str, item_id: Union[str, int], data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Update an item by ID
        
        Args:
            table: Name of the table
            item_id: ID of the item
            data: Dictionary of column names and values to update
            
        Returns:
            The updated item or None if not found
        """
        if self.mode == ConnectionMode.SQLALCHEMY:
            # SQLAlchemy implementation would go here
            if not self.db:
                raise ValueError("SQLAlchemy session not provided")
            
            # Example implementation (needs to be adapted to your models)
            model_class = self._get_model_class(table)
            item = self.db.query(model_class).filter(model_class.id == item_id).first()
            if not item:
                return None
                
            for key, value in data.items():
                setattr(item, key, value)
                
            self.db.commit()
            self.db.refresh(item)
            return item.to_dict()
        else:
            # Supabase implementation
            result = self.supabase.table(table).update(data).eq("id", item_id).execute()
            return result.data[0] if result.data else None
    
    def delete_item(self, table: str, item_id: Union[str, int]) -> bool:
        """
        Delete an item by ID
        
        Args:
            table: Name of the table
            item_id: ID of the item
            
        Returns:
            True if successful, False otherwise
        """
        if self.mode == ConnectionMode.SQLALCHEMY:
            # SQLAlchemy implementation would go here
            if not self.db:
                raise ValueError("SQLAlchemy session not provided")
            
            # Example implementation (needs to be adapted to your models)
            model_class = self._get_model_class(table)
            item = self.db.query(model_class).filter(model_class.id == item_id).first()
            if not item:
                return False
                
            self.db.delete(item)
            self.db.commit()
            return True
        else:
            # Supabase implementation
            result = self.supabase.table(table).delete().eq("id", item_id).execute()
            return bool(result.data)
    
    def list_items(self, table: str, filters: Dict[str, Any] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """
        List items from a table with optional filters
        
        Args:
            table: Name of the table
            filters: Dictionary of column names and values to filter by
            limit: Maximum number of items to return
            
        Returns:
            List of items
        """
        filters = filters or {}
        
        if self.mode == ConnectionMode.SQLALCHEMY:
            # SQLAlchemy implementation would go here
            if not self.db:
                raise ValueError("SQLAlchemy session not provided")
            
            # Example implementation (needs to be adapted to your models)
            model_class = self._get_model_class(table)
            query = self.db.query(model_class)
            
            for key, value in filters.items():
                query = query.filter(getattr(model_class, key) == value)
                
            items = query.limit(limit).all()
            return [item.to_dict() for item in items]
        else:
            # Supabase implementation
            query = self.supabase.table(table).select("*").limit(limit)
            
            for key, value in filters.items():
                query = query.eq(key, value)
                
            result = query.execute()
            return result.data
    
    def _get_model_class(self, table: str):
        """
        Get the SQLAlchemy model class for a table name
        This is a placeholder and would need to be implemented with your actual models
        """
        # This would be implemented in a real adapter to map table names to model classes
        raise NotImplementedError("This adapter doesn't implement SQLAlchemy model mapping")
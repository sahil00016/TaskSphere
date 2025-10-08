"""
TaskSphere Supabase API Integration

This script demonstrates how to use the Supabase API to interact with your database
instead of directly connecting to PostgreSQL.
"""

import os
from supabase import create_client, Client
import json

# Supabase project details
SUPABASE_URL = "https://ymuipfjtursvzmwyyscx.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InltdWlwZmp0dXJzdnptd3l5c2N4Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTk4MTY5NTcsImV4cCI6MjA3NTM5Mjk1N30.KIM_RQa8X8PRjjHXlAMPNqeqdPcPcJA12ZpnWQ0ckdM"

def setup_database():
    """Create tables in Supabase if they don't exist."""
    print("Setting up database tables...")
    
    # Initialize Supabase client
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    try:
        # We'll use SQL queries through the RPC interface to create tables
        # Create organizations table
        supabase.rpc('create_organizations_table').execute()
        print("- Organizations table created or exists")
        
        # Create users table
        supabase.rpc('create_users_table').execute()
        print("- Users table created or exists")
        
        # Create workflows table
        supabase.rpc('create_workflows_table').execute()
        print("- Workflows table created or exists")
        
        # Create tasks table
        supabase.rpc('create_tasks_table').execute()
        print("- Tasks table created or exists")
        
        print("Database setup complete!")
        return True
        
    except Exception as e:
        print(f"Error setting up database: {e}")
        print("\nNOTE: You may need to create SQL functions in Supabase for table creation.")
        print("Please check the documentation for how to create database functions.")
        return False


def test_database_operations():
    """Test basic CRUD operations with Supabase."""
    print("\nTesting database operations...")
    
    # Initialize Supabase client
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    try:
        # 1. Create a test organization
        print("Creating test organization...")
        org_data = {"name": "Test Organization"}
        org_result = supabase.table("organizations").insert(org_data).execute()
        
        if org_result.data:
            org_id = org_result.data[0]["id"]
            print(f"- Organization created with ID: {org_id}")
        else:
            print("- Failed to create organization")
            return False
        
        # 2. Create a test user
        print("Creating test user...")
        user_data = {
            "email": "test@example.com", 
            "name": "Test User",
            "password_hash": "hashed_password",  # In real app, use proper hashing
            "org_id": org_id
        }
        user_result = supabase.table("users").insert(user_data).execute()
        
        if user_result.data:
            user_id = user_result.data[0]["id"]
            print(f"- User created with ID: {user_id}")
        else:
            print("- Failed to create user")
            return False
            
        # 3. Create a test workflow
        print("Creating test workflow...")
        workflow_data = {
            "name": "Test Workflow",
            "description": "A workflow for testing",
            "user_id": user_id,
            "org_id": org_id,
            "is_active": True
        }
        workflow_result = supabase.table("workflows").insert(workflow_data).execute()
        
        if workflow_result.data:
            workflow_id = workflow_result.data[0]["id"]
            print(f"- Workflow created with ID: {workflow_id}")
        else:
            print("- Failed to create workflow")
            return False
            
        # 4. Create a test task
        print("Creating test task...")
        task_data = {
            "name": "Test Task",
            "description": "A task for testing",
            "workflow_id": workflow_id,
            "type": "API_CALL",
            "config": json.dumps({
                "url": "https://httpbin.org/get",
                "method": "GET",
                "headers": {"Content-Type": "application/json"}
            }),
            "order_index": 0,
            "is_active": True
        }
        task_result = supabase.table("tasks").insert(task_data).execute()
        
        if task_result.data:
            task_id = task_result.data[0]["id"]
            print(f"- Task created with ID: {task_id}")
        else:
            print("- Failed to create task")
            return False
            
        # 5. Read task data
        print("Reading task data...")
        read_result = supabase.table("tasks").select("*").eq("id", task_id).execute()
        
        if read_result.data:
            print(f"- Task retrieved: {read_result.data[0]['name']}")
        else:
            print("- Failed to read task")
            return False
            
        # 6. Update task
        print("Updating task...")
        update_result = supabase.table("tasks").update({"name": "Updated Test Task"}).eq("id", task_id).execute()
        
        if update_result.data:
            print(f"- Task updated: {update_result.data[0]['name']}")
        else:
            print("- Failed to update task")
            return False
            
        # 7. Delete test data (cleanup)
        print("Cleaning up test data...")
        supabase.table("tasks").delete().eq("id", task_id).execute()
        supabase.table("workflows").delete().eq("id", workflow_id).execute()
        supabase.table("users").delete().eq("id", user_id).execute()
        supabase.table("organizations").delete().eq("id", org_id).execute()
        print("- Test data cleaned up")
        
        print("All database operations completed successfully!")
        return True
        
    except Exception as e:
        print(f"Error in database operations: {e}")
        return False


if __name__ == "__main__":
    print("TaskSphere Supabase API Integration Test")
    print("=======================================")
    
    # First, check if we can connect to the API
    try:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        print("Connected to Supabase API successfully!")
        
        # Try to setup the database (requires SQL functions to be created)
        # setup_success = setup_database()
        
        # Test database operations
        # if setup_success:
        #    test_database_operations()
        
        print("\nNOTE: Database creation and operations are commented out.")
        print("To use them, you'll need to create SQL functions in Supabase.")
        print("See the documentation for details on setting up these functions.")
        
    except Exception as e:
        print(f"Failed to connect to Supabase: {e}")
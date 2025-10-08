"""
Test script that checks existing data in Supabase tables.
"""

import os
import sys
import json

# Set Supabase as the connection mode
os.environ["CONNECTION_MODE"] = "supabase_api"

# Add the project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.supabase_adapter import DatabaseAdapter


def check_table(table_name):
    """Check the contents of a table."""
    print(f"\n=== Checking {table_name} table ===")
    
    adapter = DatabaseAdapter()
    items = adapter.list_items(table_name)
    
    print(f"Found {len(items)} items in {table_name} table.")
    
    if items:
        print(f"\nFirst item in {table_name}:")
        print(json.dumps(items[0], indent=2))
    
    return items


def main():
    """Check all relevant tables."""
    print("Checking Supabase database tables...\n")
    
    # Check users
    users = check_table("users")
    
    # Check organizations
    orgs = check_table("organizations")
    
    # Check workflows
    workflows = check_table("workflows")
    
    # Check tasks
    tasks = check_table("tasks")
    
    # Check logs
    logs = check_table("workflow_logs")
    
    print("\nDatabase check complete.")
    
    return {
        "users": users,
        "organizations": orgs,
        "workflows": workflows,
        "tasks": tasks,
        "logs": logs
    }


if __name__ == "__main__":
    main()
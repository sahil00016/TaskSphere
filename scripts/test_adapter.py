"""
Test TaskSphere with Supabase adapter
"""

import os
from app.db.supabase_adapter import DatabaseAdapter
import uuid

def test_adapter_operations():
    """Test the adapter with basic CRUD operations."""
    print("Testing Supabase adapter...")
    
    # Create adapter (no SQLAlchemy session needed in API mode)
    adapter = DatabaseAdapter()
    
    # Generate a unique name for testing
    test_id = str(uuid.uuid4())[:8]
    org_name = f"Test Org {test_id}"
    
    try:
        # Create an organization
        print(f"Creating organization: {org_name}")
        org_data = {"name": org_name}
        org = adapter.create_item("organizations", org_data)
        
        if org and "id" in org:
            print(f"✓ Organization created with ID: {org['id']}")
            org_id = org["id"]
        else:
            print("✗ Failed to create organization")
            return
        
        # Get the organization
        retrieved_org = adapter.get_item("organizations", org_id)
        if retrieved_org and retrieved_org["name"] == org_name:
            print(f"✓ Organization retrieved: {retrieved_org['name']}")
        else:
            print("✗ Failed to retrieve organization")
            return
        
        # Update the organization
        new_name = f"Updated Org {test_id}"
        updated_org = adapter.update_item("organizations", org_id, {"name": new_name})
        if updated_org and updated_org["name"] == new_name:
            print(f"✓ Organization updated: {updated_org['name']}")
        else:
            print("✗ Failed to update organization")
            return
        
        # List organizations
        orgs = adapter.list_items("organizations", {"name": new_name})
        if orgs and len(orgs) > 0:
            print(f"✓ Found {len(orgs)} organizations with name '{new_name}'")
        else:
            print("✗ Failed to list organizations")
            return
        
        # Delete the organization
        deleted = adapter.delete_item("organizations", org_id)
        if deleted:
            print("✓ Organization deleted")
        else:
            print("✗ Failed to delete organization")
            return
        
        print("All adapter operations completed successfully!")
        
    except Exception as e:
        print(f"Error in adapter operations: {e}")

if __name__ == "__main__":
    # Make sure we're in API mode
    os.environ["CONNECTION_MODE"] = "supabase_api"
    test_adapter_operations()
"""
Simple test for TeamsClient creation to diagnose configuration issues
"""

import os
import sys
import inspect
from pathlib import Path
from dotenv import load_dotenv

# Add project root to path
script_dir = Path(__file__).resolve().parent
project_root = script_dir.parent
sys.path.insert(0, str(project_root))

# Load environment variables
print("Loading environment variables...")
load_dotenv(dotenv_path=project_root / ".env")

# Print environment variables
print(f"MS_TEAMS_CLIENT_ID: {os.getenv('MS_TEAMS_CLIENT_ID')[:5]}***")
print(f"MS_TEAMS_CLIENT_SECRET: {'*' * 5} (hidden)")
print(f"MS_TEAMS_TENANT_ID: {os.getenv('MS_TEAMS_TENANT_ID')[:5]}***")

# Import TeamsClient
try:
    from app.integrations.teams import TeamsClient
    print("Successfully imported TeamsClient")
except ImportError as e:
    print(f"Failed to import TeamsClient: {e}")
    sys.exit(1)

# Inspect TeamsClient
print("\nInspecting TeamsClient class:")
print(f"TeamsClient signature: {inspect.signature(TeamsClient.__init__)}")
print(f"TeamsClient required parameters: {[p for p in inspect.signature(TeamsClient.__init__).parameters.values() if p.default == inspect.Parameter.empty]}")

# Try creating TeamsClient
try:
    print("\nTrying to create TeamsClient...")
    client = TeamsClient(
        client_id=os.getenv("MS_TEAMS_CLIENT_ID"),
        client_secret=os.getenv("MS_TEAMS_CLIENT_SECRET"),
        tenant_id=os.getenv("MS_TEAMS_TENANT_ID")
    )
    print("Successfully created TeamsClient")
    print(f"API URL: {client.api_url}")
    print(f"Auth URL: {client.auth_url}")
except Exception as e:
    print(f"Error creating TeamsClient: {e}")
    import traceback
    traceback.print_exc()
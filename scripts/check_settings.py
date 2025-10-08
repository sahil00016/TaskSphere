"""
Test what settings object is getting
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add project root to path
script_dir = Path(__file__).resolve().parent
project_root = script_dir.parent
sys.path.insert(0, str(project_root))

# Load environment variables
print("Loading environment variables...")
load_dotenv(Path(".") / ".env")

# Import settings
try:
    from app.core.config import settings
    print("Settings imported successfully")
    
    # Check various fields to diagnose the issue
    print(f"PROJECT_NAME: {settings.PROJECT_NAME}")
    
    try:
        print(f"MS_TEAMS_CLIENT_ID: {settings.MS_TEAMS_CLIENT_ID}")
    except Exception as e:
        print(f"Error accessing MS_TEAMS_CLIENT_ID: {e}")
        
    try:
        print(f"MS_TEAMS_CLIENT_SECRET: {settings.MS_TEAMS_CLIENT_SECRET}")
    except Exception as e:
        print(f"Error accessing MS_TEAMS_CLIENT_SECRET: {e}")
        
    try:
        print(f"MS_TEAMS_TENANT_ID: {settings.MS_TEAMS_TENANT_ID}")
    except Exception as e:
        print(f"Error accessing MS_TEAMS_TENANT_ID: {e}")
        
    # Try direct access
    print("\nDirect access:")
    print(f"MS_TEAMS_CLIENT_ID from env: {os.getenv('MS_TEAMS_CLIENT_ID')}")
    print(f"MS_TEAMS_CLIENT_SECRET from env: {os.getenv('MS_TEAMS_CLIENT_SECRET')}")
    print(f"MS_TEAMS_TENANT_ID from env: {os.getenv('MS_TEAMS_TENANT_ID')}")
    
    # Check if fields are missing
    attrs = [attr for attr in dir(settings) if not attr.startswith('_')]
    print("\nAvailable settings attributes:")
    for attr in attrs:
        print(f"- {attr}")
    
except Exception as e:
    print(f"Error importing settings: {e}")
    import traceback
    traceback.print_exc()
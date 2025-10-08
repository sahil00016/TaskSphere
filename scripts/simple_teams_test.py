"""
Simple Teams Client Test
"""

import os
import sys
import asyncio
from dotenv import load_dotenv
from pathlib import Path

# Add project root to path
script_dir = Path(__file__).resolve().parent
project_root = script_dir.parent
sys.path.insert(0, str(project_root))

# Load environment variables
print("Loading environment variables...")
load_dotenv(Path(".") / ".env")

# Import directly from module
from app.integrations.teams import TeamsClient

async def main():
    # Create client with direct values
    client = TeamsClient(
        client_id=os.getenv("MS_TEAMS_CLIENT_ID"),
        client_secret=os.getenv("MS_TEAMS_CLIENT_SECRET"),
        tenant_id=os.getenv("MS_TEAMS_TENANT_ID")
    )
    
    print("Client created successfully!")
    print(f"API URL: {client.api_url}")
    print(f"Auth URL: {client.auth_url}")
    
    # Try to get an access token
    try:
        token = await client._get_access_token()
        print(f"Successfully got token: {token[:10]}...")
    except Exception as e:
        print(f"Error getting token: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
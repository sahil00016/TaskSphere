"""
Very simple test for environment variables
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
print("Loading environment variables...")
load_dotenv(Path(".") / ".env")

# Print environment variables
print(f"MS_TEAMS_CLIENT_ID: {os.getenv('MS_TEAMS_CLIENT_ID')}")
print(f"MS_TEAMS_CLIENT_SECRET: {os.getenv('MS_TEAMS_CLIENT_SECRET')}")
print(f"MS_TEAMS_TENANT_ID: {os.getenv('MS_TEAMS_TENANT_ID')}")
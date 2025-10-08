"""
Test preparation script for Microsoft Teams Integration

This script checks if all prerequisites are in place to test the Microsoft Teams integration
and provides instructions on what needs to be set up.
"""

import os
import sys
from pathlib import Path
import logging
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Add the project root to the Python path
script_dir = Path(__file__).resolve().parent
project_root = script_dir.parent
sys.path.insert(0, str(project_root))

# Try to import required modules
try:
    from app.integrations.teams import TeamsClient
    from app.schemas.task import TaskCreate
    from app.db.models.task import TaskType
    logger.info("✅ All required modules found")
except ImportError as e:
    logger.error(f"❌ Failed to import required modules: {str(e)}")
    logger.error("   Make sure the project structure is correct")
    sys.exit(1)

# Check if .env file exists
env_file = project_root / ".env"
if env_file.exists():
    logger.info(f"✅ .env file found at {env_file}")
    load_dotenv(dotenv_path=env_file)
else:
    logger.warning(f"⚠️ No .env file found at {env_file}")
    logger.warning("   Consider creating one from env.template")

# Check required environment variables
required_vars = ["MS_TEAMS_CLIENT_ID", "MS_TEAMS_CLIENT_SECRET", "MS_TEAMS_TENANT_ID"]
missing_vars = [var for var in required_vars if not os.getenv(var)]

if not missing_vars:
    logger.info("✅ All required environment variables are set")
else:
    logger.error(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
    logger.error("   Please set these in your .env file or environment")

# Check for Teams client initialization
try:
    client = TeamsClient()
    logger.info(f"✅ TeamsClient initialized with:")
    logger.info(f"   - Client ID: {client.client_id[:5]}{'*' * 10 if client.client_id else ''}")
    logger.info(f"   - Tenant ID: {client.tenant_id[:5]}{'*' * 10 if client.tenant_id else ''}")
    logger.info(f"   - Client Secret: {'*' * 10 if client.client_secret else 'Not set'}")
except Exception as e:
    logger.error(f"❌ Failed to initialize TeamsClient: {str(e)}")


def print_testing_instructions():
    """Print instructions for testing the integration"""
    print("\n" + "=" * 80)
    print("MICROSOFT TEAMS INTEGRATION TESTING INSTRUCTIONS")
    print("=" * 80)
    
    print("\nTo test the Microsoft Teams integration, you will need:")
    
    print("\n1. Microsoft Azure App Registration:")
    print("   - An Azure account with admin rights")
    print("   - A registered application in Azure AD")
    print("   - Application (client) ID")
    print("   - Client secret")
    print("   - Tenant ID")
    
    print("\n2. Required Permissions:")
    print("   - Microsoft Graph > ChannelMessage.Send")
    print("   - Microsoft Graph > Group.ReadWrite.All")
    print("   - Microsoft Graph > Tasks.ReadWrite")
    
    print("\n3. Teams Information:")
    print("   - A Teams channel ID")
    print("   - A Teams group ID")
    print("   - A Teams planner ID")
    
    print("\n4. Environment Variables:")
    print("   - MS_TEAMS_CLIENT_ID")
    print("   - MS_TEAMS_CLIENT_SECRET")
    print("   - MS_TEAMS_TENANT_ID")
    
    print("\nOnce you have all these details, create or update your .env file with:")
    print("""
    MS_TEAMS_CLIENT_ID=your_client_id
    MS_TEAMS_CLIENT_SECRET=your_client_secret
    MS_TEAMS_TENANT_ID=your_tenant_id
    """)
    
    print("\nThen run the test script:")
    print("    python scripts/test_teams_integration.py")
    print("\nThis script will let you test:")
    print("1. Sending a message to a Teams channel")
    print("2. Creating a task in a Teams planner")
    print("3. Executing a task through the workflow engine")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    print_testing_instructions()
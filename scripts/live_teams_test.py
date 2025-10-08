"""
Live Microsoft Teams Integration Test

This script tests the Microsoft Teams integration with real credentials from the .env file.
It provides clear output to help troubleshoot any issues.
"""

import os
import sys
import asyncio
import logging
import datetime
from dotenv import load_dotenv
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)
logger = logging.getLogger(__name__)

# Add project root to path
script_dir = Path(__file__).resolve().parent
project_root = script_dir.parent
sys.path.insert(0, str(project_root))

print("\n" + "=" * 80)
print("MICROSOFT TEAMS INTEGRATION LIVE TEST".center(80))
print("=" * 80 + "\n")

# Load environment variables
print("Loading environment variables...")
load_dotenv(dotenv_path=project_root / ".env")

# Check required environment variables
required_vars = ["MS_TEAMS_CLIENT_ID", "MS_TEAMS_CLIENT_SECRET", "MS_TEAMS_TENANT_ID"]
missing_vars = [var for var in required_vars if not os.getenv(var)]

if missing_vars:
    print(f"❌ Error: Missing required environment variables: {', '.join(missing_vars)}")
    print("   Please set these in your .env file.")
    sys.exit(1)
else:
    print("✅ All required environment variables are set")
    print(f"   Client ID: {os.getenv('MS_TEAMS_CLIENT_ID')[:5]}***")
    print(f"   Tenant ID: {os.getenv('MS_TEAMS_TENANT_ID')[:5]}***")
    print(f"   Client Secret: {'*' * 10} (hidden)")

# Import Teams integration
try:
    from app.integrations.teams import TeamsClient
    from app.schemas.task import TaskCreate
    from app.db.models.task import TaskType
    print("✅ Successfully imported Teams integration modules")
except ImportError as e:
    print(f"❌ Error: Failed to import required modules: {str(e)}")
    print("  This might be because TaskCreate is missing from app.schemas.task")
    print("  or TaskType.TEAMS is not defined")
    import traceback
    traceback.print_exc()
    sys.exit(1)

async def test_authentication():
    """Test authentication with Microsoft Graph API"""
    print("\nTesting authentication with Microsoft Graph API...")
    
    try:
        # Create Teams client (which will try to get an access token)
        client = TeamsClient()
        
        # Try to get an access token explicitly
        token = await client._get_access_token()
        
        if token:
            print(f"✅ Successfully authenticated with Microsoft Graph API")
            print(f"   Token: {token[:10]}*** (truncated)")
            return client
        else:
            print("❌ Failed to get access token (returned None)")
            return None
    except Exception as e:
        print(f"❌ Authentication failed: {str(e)}")
        return None

async def test_send_message(client):
    """Test sending a message to a Teams channel"""
    print("\nTesting sending a message to a Teams channel...")
    
    # Get channel ID from user
    channel_id = input("Enter Teams channel ID: ")
    
    if not channel_id:
        print("❌ No channel ID provided, skipping test")
        return False
    
    try:
        # Send a test message
        import datetime
        message = "Hello from TaskSphere! This is a test message sent at " + \
                  f"{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        print(f"Sending message: '{message}'")
        print(f"to channel ID: {channel_id}")
        
        result = await client.send_message_to_channel(channel_id, message)
        
        print(f"✅ Message sent successfully!")
        print(f"   Response: {result}")
        return True
    except Exception as e:
        print(f"❌ Failed to send message: {str(e)}")
        return False

async def test_create_task(client):
    """Test creating a task in Teams planner"""
    print("\nTesting creating a task in Teams planner...")
    
    # Get group and planner IDs from user
    group_id = input("Enter Teams group ID: ")
    if not group_id:
        print("❌ No group ID provided, skipping test")
        return False
    
    planner_id = input("Enter Teams planner ID: ")
    if not planner_id:
        print("❌ No planner ID provided, skipping test")
        return False
    
    try:
        # Create a test task
        current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
        title = f"TaskSphere Test Task ({current_time})"
        description = "This is a test task created by TaskSphere integration."
        
        print(f"Creating task: '{title}'")
        print(f"in group ID: {group_id}")
        print(f"and planner ID: {planner_id}")
        
        result = await client.create_task_in_planner(
            group_id, planner_id, title, description
        )
        
        print(f"✅ Task created successfully!")
        print(f"   Response: {result}")
        return True
    except Exception as e:
        print(f"❌ Failed to create task: {str(e)}")
        return False

async def test_workflow_execution(client):
    """Test executing a task through the workflow engine"""
    print("\nTesting task execution through workflow engine...")
    
    # Choose an action type
    action_type = input("Choose action type (message/task): ").lower()
    
    if action_type == "message":
        channel_id = input("Enter Teams channel ID: ")
        if not channel_id:
            print("❌ No channel ID provided, skipping test")
            return False
        
        try:
            # Create a message task
            task_data = TaskCreate(
                title="Test Teams Message",
                description="Send a test message to Teams",
                task_type=TaskType.TEAMS,
                integration_params={
                    "action": "send_message",
                    "channel_id": channel_id,
                    "message": f"Test workflow message from TaskSphere at {datetime.datetime.now().strftime('%H:%M:%S')}"
                },
                retry_strategy="exponential",
                max_retries=3
            )
            
            print(f"Executing message task to channel: {channel_id}")
            print(f"Message: {task_data.integration_params['message']}")
            
            result = await client.execute_task(task_data)
            
            print(f"✅ Task executed successfully!")
            print(f"   Result: {result}")
            return True
        except Exception as e:
            print(f"❌ Failed to execute message task: {str(e)}")
            return False
    
    elif action_type == "task":
        group_id = input("Enter Teams group ID: ")
        if not group_id:
            print("❌ No group ID provided, skipping test")
            return False
        
        planner_id = input("Enter Teams planner ID: ")
        if not planner_id:
            print("❌ No planner ID provided, skipping test")
            return False
        
        try:
            # Create a planner task
            task_data = TaskCreate(
                title="Test Teams Planner Task",
                description="Create a test task in Teams planner",
                task_type=TaskType.TEAMS,
                integration_params={
                    "action": "create_task",
                    "group_id": group_id,
                    "planner_id": planner_id,
                    "task_title": f"Test Task from Workflow ({datetime.datetime.now().strftime('%H:%M')})",
                    "task_description": "This is a test task created via workflow"
                },
                retry_strategy="exponential",
                max_retries=3
            )
            
            print(f"Executing task creation in planner: {planner_id}")
            print(f"Task title: {task_data.integration_params['task_title']}")
            
            result = await client.execute_task(task_data)
            
            print(f"✅ Task executed successfully!")
            print(f"   Result: {result}")
            return True
        except Exception as e:
            print(f"❌ Failed to execute planner task: {str(e)}")
            return False
    
    else:
        print("❌ Invalid action type. Please choose 'message' or 'task'")
        return False

async def main():
    """Main function to run the tests"""
    print("\nStarting Microsoft Teams integration live tests...\n")
    
    # Test authentication
    client = await test_authentication()
    if not client:
        print("❌ Authentication failed, cannot continue with tests.")
        return
    
    # Display test menu
    print("\n" + "-" * 40)
    print("TEST MENU")
    print("-" * 40)
    print("1: Send message to Teams channel")
    print("2: Create task in Teams planner")
    print("3: Execute task through workflow engine")
    print("4: Run all tests")
    print("0: Exit")
    
    choice = input("\nEnter your choice (0-4): ")
    
    if choice == "1":
        await test_send_message(client)
    elif choice == "2":
        await test_create_task(client)
    elif choice == "3":
        await test_workflow_execution(client)
    elif choice == "4":
        print("\nRunning all tests sequentially...\n")
        msg_result = await test_send_message(client)
        task_result = await test_create_task(client)
        workflow_result = await test_workflow_execution(client)
        
        # Print summary
        print("\n" + "=" * 40)
        print("TEST RESULTS SUMMARY")
        print("=" * 40)
        print(f"Send message test: {'✅ Passed' if msg_result else '❌ Failed'}")
        print(f"Create task test: {'✅ Passed' if task_result else '❌ Failed'}")
        print(f"Workflow test: {'✅ Passed' if workflow_result else '❌ Failed'}")
    elif choice == "0":
        print("Exiting tests.")
        return
    else:
        print("Invalid choice. Exiting.")


if __name__ == "__main__":
    try:
        # First try creating a TeamsClient to check configuration
        client = TeamsClient(
            client_id=os.getenv("MS_TEAMS_CLIENT_ID"),
            client_secret=os.getenv("MS_TEAMS_CLIENT_SECRET"),
            tenant_id=os.getenv("MS_TEAMS_TENANT_ID")
        )
        
        # If client creation worked, run the main function
        asyncio.run(main())
        
        print("\n" + "=" * 80)
        print("Test completed. Check the output above for results.")
        print("=" * 80)
    except KeyboardInterrupt:
        print("\nTest interrupted by user.")
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        import traceback
        print("ERROR: Configuration error: 'field'")
        print("Please ensure all required environment variables are set in .env file or environment")
        traceback.print_exc()
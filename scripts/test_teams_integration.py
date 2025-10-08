"""
Test script for Microsoft Teams Integration

This script demonstrates how to use the TeamsClient for sending messages
and creating tasks in Microsoft Teams.

Usage:
    python test_teams_integration.py

Environment variables required:
    - MS_TEAMS_CLIENT_ID
    - MS_TEAMS_CLIENT_SECRET
    - MS_TEAMS_TENANT_ID
"""

import os
import asyncio
import sys
import logging
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.integrations.teams import TeamsClient
from app.schemas.task import TaskCreate
from app.db.models.task import TaskType

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Check if required environment variables are set
required_vars = ["MS_TEAMS_CLIENT_ID", "MS_TEAMS_CLIENT_SECRET", "MS_TEAMS_TENANT_ID"]
missing_vars = [var for var in required_vars if not os.getenv(var)]

if missing_vars:
    logger.error(f"Missing required environment variables: {', '.join(missing_vars)}")
    logger.error("Please set these in your .env file or environment.")
    sys.exit(1)


async def test_send_message():
    """Test sending a message to a Teams channel."""
    client = TeamsClient()
    
    # Replace with a valid channel ID
    channel_id = input("Enter Teams channel ID: ")
    
    logger.info("Sending test message to Microsoft Teams channel...")
    try:
        result = await client.send_message_to_channel(
            channel_id,
            "Hello from TaskSphere! This is a test message from the integration."
        )
        logger.info(f"Message sent successfully: {result}")
        return True
    except Exception as e:
        logger.error(f"Failed to send message: {str(e)}")
        return False


async def test_create_task():
    """Test creating a task in Teams planner."""
    client = TeamsClient()
    
    # Replace with valid group and planner IDs
    group_id = input("Enter Teams group ID: ")
    planner_id = input("Enter Teams planner ID: ")
    
    logger.info("Creating test task in Microsoft Teams planner...")
    try:
        result = await client.create_task_in_planner(
            group_id,
            planner_id,
            "TaskSphere Test Task",
            "This is a test task created by TaskSphere integration."
        )
        logger.info(f"Task created successfully: {result}")
        return True
    except Exception as e:
        logger.error(f"Failed to create task: {str(e)}")
        return False


async def test_workflow_execution():
    """Test executing a Teams task through the workflow engine."""
    client = TeamsClient()
    
    # Choose an action type
    action_type = input("Choose action type (message/task): ").lower()
    
    if action_type == "message":
        channel_id = input("Enter Teams channel ID: ")
        
        task_data = TaskCreate(
            title="Test Teams Message",
            description="Send a test message to Teams",
            task_type=TaskType.TEAMS,
            integration_params={
                "action": "send_message",
                "channel_id": channel_id,
                "message": "Test workflow message from TaskSphere"
            },
            retry_strategy="exponential",
            max_retries=3
        )
    elif action_type == "task":
        group_id = input("Enter Teams group ID: ")
        planner_id = input("Enter Teams planner ID: ")
        
        task_data = TaskCreate(
            title="Test Teams Planner Task",
            description="Create a test task in Teams planner",
            task_type=TaskType.TEAMS,
            integration_params={
                "action": "create_task",
                "group_id": group_id,
                "planner_id": planner_id,
                "task_title": "Test Workflow Task",
                "task_description": "This is a test task created via workflow"
            },
            retry_strategy="exponential",
            max_retries=3
        )
    else:
        logger.error("Invalid action type. Please choose 'message' or 'task'")
        return False
    
    logger.info("Executing Teams task through workflow...")
    try:
        result = await client.execute_task(task_data)
        logger.info(f"Task executed successfully: {result}")
        return True
    except Exception as e:
        logger.error(f"Failed to execute task: {str(e)}")
        return False


async def main():
    """Main function to run the tests."""
    print("\n===== Microsoft Teams Integration Test =====\n")
    print("This script tests the Microsoft Teams integration for TaskSphere.")
    print("Make sure you have the required environment variables set in your .env file.\n")
    
    choice = input("Choose test (1=Send Message, 2=Create Task, 3=Workflow Execution): ")
    
    success = False
    
    if choice == "1":
        success = await test_send_message()
    elif choice == "2":
        success = await test_create_task()
    elif choice == "3":
        success = await test_workflow_execution()
    else:
        print("Invalid choice. Please enter 1, 2, or 3.")
        return
    
    if success:
        print("\n✅ Test completed successfully!")
    else:
        print("\n❌ Test failed. Check the logs for details.")


if __name__ == "__main__":
    asyncio.run(main())
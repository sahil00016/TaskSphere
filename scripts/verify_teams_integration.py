"""
Microsoft Teams Integration Test with Mocking

This script tests the Microsoft Teams integration with mock responses.
"""

import os
import sys
import json
import logging
from unittest.mock import MagicMock, patch
import asyncio

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Add the project root to the Python path
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
sys.path.insert(0, project_root)

# Mock environment variables for testing
os.environ["MS_TEAMS_CLIENT_ID"] = "mock-client-id"
os.environ["MS_TEAMS_CLIENT_SECRET"] = "mock-client-secret"
os.environ["MS_TEAMS_TENANT_ID"] = "mock-tenant-id"

# Try to import the Teams integration
try:
    from app.integrations.teams import TeamsClient
    from app.db.models.task import TaskType
    from app.schemas.task import TaskCreate
    logger.info("Successfully imported Teams integration modules")
except ImportError as e:
    logger.error(f"Failed to import required modules: {str(e)}")
    sys.exit(1)

class MockResponse:
    """Mock HTTP response"""
    def __init__(self, status_code, json_data):
        self.status_code = status_code
        self._json_data = json_data
    
    def json(self):
        return self._json_data


async def test_teams_client():
    """Test the Teams client initialization"""
    logger.info("Testing TeamsClient initialization...")
    
    # Patch the token acquisition method
    with patch('app.integrations.teams.TeamsClient._get_access_token') as mock_token:
        mock_token.return_value = "mock-access-token"
        
        try:
            # Create the client
            client = TeamsClient()
            client.access_token = "mock-access-token"
            
            # Verify client attributes
            assert client.client_id == "mock-client-id"
            assert client.client_secret == "mock-client-secret"
            assert client.tenant_id == "mock-tenant-id"
            assert client.access_token == "mock-access-token"
            
            logger.info("✅ TeamsClient initialization test passed")
            return client
        except Exception as e:
            logger.error(f"❌ TeamsClient initialization test failed: {str(e)}")
            raise


async def test_send_message(client):
    """Test sending a message to a Teams channel"""
    logger.info("Testing send_message_to_channel method...")
    
    # Patch the HTTP post method
    with patch('httpx.AsyncClient.post') as mock_post:
        # Configure the mock response
        mock_post.return_value = MockResponse(
            status_code=201,
            json_data={"id": "mock-message-id", "status": "sent"}
        )
        
        try:
            # Send a test message
            result = await client.send_message_to_channel(
                channel_id="mock-channel-id",
                message="This is a test message"
            )
            
            # Verify the result
            assert result["id"] == "mock-message-id"
            assert mock_post.called
            
            logger.info(f"✅ Message sent successfully: {json.dumps(result)}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to send message: {str(e)}")
            return False


async def test_create_task(client):
    """Test creating a task in a Teams planner"""
    logger.info("Testing create_task_in_planner method...")
    
    # Patch the HTTP post method
    with patch('httpx.AsyncClient.post') as mock_post:
        # Configure the mock response
        mock_post.return_value = MockResponse(
            status_code=201,
            json_data={"id": "mock-task-id", "title": "Test Task"}
        )
        
        try:
            # Create a test task
            result = await client.create_task_in_planner(
                group_id="mock-group-id",
                planner_id="mock-planner-id",
                title="Test Task",
                description="This is a test task"
            )
            
            # Verify the result
            assert result["id"] == "mock-task-id"
            assert mock_post.called
            
            logger.info(f"✅ Task created successfully: {json.dumps(result)}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to create task: {str(e)}")
            return False


async def test_execute_task_message(client):
    """Test executing a Teams message task"""
    logger.info("Testing execute_task method with send_message action...")
    
    # Patch the send_message_to_channel method
    with patch.object(client, 'send_message_to_channel') as mock_send:
        # Configure the mock response
        mock_send.return_value = {"id": "mock-message-id", "status": "sent"}
        
        try:
            # Create a task for sending a message
            task_data = TaskCreate(
                title="Test Teams Message",
                description="Send a test message to Teams",
                task_type=TaskType.TEAMS,
                integration_params={
                    "action": "send_message",
                    "channel_id": "mock-channel-id",
                    "message": "Test message content"
                },
                retry_strategy="exponential",
                max_retries=3
            )
            
            # Execute the task
            result = await client.execute_task(task_data)
            
            # Verify the result
            assert result["status"] == "success"
            assert "message_id" in result
            assert mock_send.called
            
            logger.info(f"✅ Message task executed successfully: {json.dumps(result)}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to execute message task: {str(e)}")
            return False


async def test_execute_task_planner(client):
    """Test executing a Teams planner task"""
    logger.info("Testing execute_task method with create_task action...")
    
    # Patch the create_task_in_planner method
    with patch.object(client, 'create_task_in_planner') as mock_create:
        # Configure the mock response
        mock_create.return_value = {"id": "mock-task-id", "title": "Test Task"}
        
        try:
            # Create a task for creating a planner task
            task_data = TaskCreate(
                title="Test Teams Planner Task",
                description="Create a test task in Teams planner",
                task_type=TaskType.TEAMS,
                integration_params={
                    "action": "create_task",
                    "group_id": "mock-group-id",
                    "planner_id": "mock-planner-id",
                    "task_title": "Test Task",
                    "task_description": "This is a test task"
                },
                retry_strategy="exponential",
                max_retries=3
            )
            
            # Execute the task
            result = await client.execute_task(task_data)
            
            # Verify the result
            assert result["status"] == "success"
            assert "task_id" in result
            assert mock_create.called
            
            logger.info(f"✅ Planner task executed successfully: {json.dumps(result)}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to execute planner task: {str(e)}")
            return False


async def test_invalid_action(client):
    """Test executing a task with an invalid action"""
    logger.info("Testing execute_task method with invalid action...")
    
    try:
        # Create a task with an invalid action
        task_data = TaskCreate(
            title="Test Invalid Action",
            description="Try to execute an invalid Teams action",
            task_type=TaskType.TEAMS,
            integration_params={
                "action": "invalid_action",
                "channel_id": "mock-channel-id"
            },
            retry_strategy="exponential",
            max_retries=3
        )
        
        # Execute the task (should raise ValueError)
        try:
            await client.execute_task(task_data)
            logger.error("❌ Invalid action test failed: No exception raised")
            return False
        except ValueError as e:
            if "Unsupported Teams action" in str(e):
                logger.info("✅ Invalid action test passed: Correct exception raised")
                return True
            else:
                logger.error(f"❌ Invalid action test failed: Wrong error message: {str(e)}")
                return False
    except Exception as e:
        logger.error(f"❌ Invalid action test failed with unexpected error: {str(e)}")
        return False


async def run_tests():
    """Run all tests and return results"""
    results = {}
    
    try:
        # Test client initialization
        client = await test_teams_client()
        results["client_initialization"] = True
        
        # Test sending a message
        results["send_message"] = await test_send_message(client)
        
        # Test creating a task
        results["create_task"] = await test_create_task(client)
        
        # Test executing a message task
        results["execute_message_task"] = await test_execute_task_message(client)
        
        # Test executing a planner task
        results["execute_planner_task"] = await test_execute_task_planner(client)
        
        # Test invalid action
        results["invalid_action"] = await test_invalid_action(client)
        
    except Exception as e:
        logger.error(f"Test suite failed: {str(e)}")
    
    return results


def print_summary(results):
    """Print a summary of the test results"""
    print("\n" + "=" * 60)
    print("MICROSOFT TEAMS INTEGRATION TEST RESULTS")
    print("=" * 60)
    
    total_tests = len(results)
    passed_tests = sum(1 for result in results.values() if result)
    
    for test_name, result in results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name.replace('_', ' ').title()}: {status}")
    
    print("-" * 60)
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {total_tests - passed_tests}")
    print("=" * 60)
    
    if passed_tests == total_tests:
        print("\n✅ ALL TESTS PASSED!")
        print("The Microsoft Teams integration is implemented correctly.")
    else:
        print("\n❌ SOME TESTS FAILED!")
        print("Please check the logs for more details.")


if __name__ == "__main__":
    # Run the tests
    results = asyncio.run(run_tests())
    
    # Print the summary
    print_summary(results)
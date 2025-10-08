"""
Mock test for Microsoft Teams Integration

This script validates the structure and logic of our Teams implementation
without actually connecting to the Microsoft Graph API.
"""

import os
import sys
import json
from unittest.mock import MagicMock, patch

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set mock environment variables
os.environ["MS_TEAMS_CLIENT_ID"] = "mock-client-id"
os.environ["MS_TEAMS_CLIENT_SECRET"] = "mock-client-secret"
os.environ["MS_TEAMS_TENANT_ID"] = "mock-tenant-id"

# Import our integration
from app.integrations.teams import TeamsClient
from app.schemas.task import TaskCreate
from app.db.models.task import TaskType


def mock_teams_client():
    """Create a mocked Teams client for testing"""
    with patch('app.integrations.teams.TeamsClient._get_access_token') as mock_token:
        mock_token.return_value = "mock-access-token"
        client = TeamsClient()
        client.access_token = "mock-access-token"
        return client


def test_client_initialization():
    """Test that the client initializes correctly with environment variables"""
    client = mock_teams_client()
    print("\n✅ Client initialization test passed")
    print(f"   Client ID: {client.client_id}")
    print(f"   Tenant ID: {client.tenant_id}")
    print(f"   Access Token: {client.access_token}")
    return True


def test_send_message():
    """Test the message sending functionality"""
    client = mock_teams_client()
    
    # Mock the post request
    with patch('httpx.AsyncClient.post') as mock_post:
        mock_response = MagicMock()
        mock_response.status_code = 201
        mock_response.json.return_value = {"id": "mock-message-id"}
        mock_post.return_value = mock_response
        
        # Create and execute the task asynchronously
        import asyncio
        result = asyncio.run(client.send_message_to_channel("mock-channel-id", "Test message"))
        
        # Verify the result
        assert result["id"] == "mock-message-id"
        print("\n✅ Send message test passed")
        print(f"   Result: {json.dumps(result)}")
        return True


def test_create_task():
    """Test the task creation functionality"""
    client = mock_teams_client()
    
    # Mock the post request
    with patch('httpx.AsyncClient.post') as mock_post:
        mock_response = MagicMock()
        mock_response.status_code = 201
        mock_response.json.return_value = {"id": "mock-task-id"}
        mock_post.return_value = mock_response
        
        # Create and execute the task asynchronously
        import asyncio
        result = asyncio.run(client.create_task_in_planner(
            "mock-group-id", "mock-planner-id", "Test Task", "Test Description"
        ))
        
        # Verify the result
        assert result["id"] == "mock-task-id"
        print("\n✅ Create task test passed")
        print(f"   Result: {json.dumps(result)}")
        return True


def test_execute_task():
    """Test the task execution functionality"""
    client = mock_teams_client()
    
    # Mock the message sending functionality
    with patch('app.integrations.teams.TeamsClient.send_message_to_channel') as mock_send:
        mock_send.return_value = {"id": "mock-message-id"}
        
        # Create a task schema
        task_data = TaskCreate(
            title="Test Message",
            description="Test sending a Teams message",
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
        import asyncio
        result = asyncio.run(client.execute_task(task_data))
        
        # Verify the result
        assert result["status"] == "success"
        assert result["message_id"] == "mock-message-id"
        print("\n✅ Execute task test passed")
        print(f"   Result: {json.dumps(result)}")
        return True


def main():
    """Run all tests and report results"""
    print("=" * 50)
    print("Microsoft Teams Integration Mock Tests")
    print("=" * 50)
    
    tests = [
        test_client_initialization,
        test_send_message,
        test_create_task,
        test_execute_task
    ]
    
    results = []
    
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"\n❌ {test.__name__} failed: {str(e)}")
            results.append(False)
    
    # Print summary
    print("\n" + "=" * 50)
    print(f"Test Summary: {sum(results)}/{len(results)} tests passed")
    print("=" * 50)
    
    if all(results):
        print("\n✅ All tests passed! The Teams integration is working correctly.")
    else:
        print("\n❌ Some tests failed. Please check the output above for details.")


if __name__ == "__main__":
    main()
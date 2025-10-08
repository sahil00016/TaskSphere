import pytest
from unittest.mock import patch, MagicMock
from app.integrations.teams import TeamsClient
from app.schemas.task import TaskCreate
from app.db.models.task import TaskType


@pytest.fixture
def teams_client():
    """Create a Teams client with mocked authentication."""
    with patch('app.integrations.teams.TeamsClient._get_access_token') as mock_token:
        mock_token.return_value = "fake-access-token"
        client = TeamsClient()
        client.access_token = "fake-access-token"
        yield client


@pytest.fixture
def mock_http_response():
    """Create a mock HTTP response."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"id": "message-123"}
    return mock_response


def test_teams_client_initialization():
    """Test that the Teams client initializes correctly."""
    with patch('app.core.config.Settings.MS_TEAMS_CLIENT_ID', "test-client-id"), \
         patch('app.core.config.Settings.MS_TEAMS_CLIENT_SECRET', "test-client-secret"), \
         patch('app.core.config.Settings.MS_TEAMS_TENANT_ID', "test-tenant-id"), \
         patch('app.integrations.teams.TeamsClient._get_access_token') as mock_token:
        
        mock_token.return_value = "fake-access-token"
        client = TeamsClient()
        
        assert client.client_id == "test-client-id"
        assert client.client_secret == "test-client-secret"
        assert client.tenant_id == "test-tenant-id"
        assert client.access_token == "fake-access-token"


@patch('httpx.AsyncClient.post')
async def test_send_message_to_channel(mock_post, teams_client, mock_http_response):
    """Test sending a message to a Teams channel."""
    mock_post.return_value = mock_http_response
    
    channel_id = "test-channel-id"
    message = "Test message from TaskSphere"
    
    result = await teams_client.send_message_to_channel(channel_id, message)
    
    mock_post.assert_called_once()
    assert result["id"] == "message-123"


@patch('httpx.AsyncClient.post')
async def test_create_task_in_planner(mock_post, teams_client, mock_http_response):
    """Test creating a task in Teams planner."""
    mock_post.return_value = mock_http_response
    
    group_id = "test-group-id"
    planner_id = "test-planner-id"
    title = "Test Task"
    description = "This is a test task from TaskSphere"
    
    result = await teams_client.create_task_in_planner(
        group_id, planner_id, title, description
    )
    
    mock_post.assert_called_once()
    assert result["id"] == "message-123"


@patch('app.integrations.teams.TeamsClient.send_message_to_channel')
@patch('app.integrations.teams.TeamsClient.create_task_in_planner')
async def test_execute_teams_task_message(mock_create_task, mock_send_message, teams_client):
    """Test executing a Teams message task."""
    mock_send_message.return_value = {"id": "message-123"}
    
    task_data = TaskCreate(
        title="Test Teams Message",
        description="Send a test message to Teams",
        task_type=TaskType.TEAMS,
        integration_params={
            "action": "send_message",
            "channel_id": "test-channel-id",
            "message": "Test message content"
        },
        retry_strategy="exponential",
        max_retries=3
    )
    
    result = await teams_client.execute_task(task_data)
    
    mock_send_message.assert_called_once_with(
        "test-channel-id", "Test message content"
    )
    mock_create_task.assert_not_called()
    assert result["status"] == "success"
    assert "message_id" in result


@patch('app.integrations.teams.TeamsClient.send_message_to_channel')
@patch('app.integrations.teams.TeamsClient.create_task_in_planner')
async def test_execute_teams_task_planner(mock_create_task, mock_send_message, teams_client):
    """Test executing a Teams planner task."""
    mock_create_task.return_value = {"id": "task-456"}
    
    task_data = TaskCreate(
        title="Test Teams Planner Task",
        description="Create a test task in Teams planner",
        task_type=TaskType.TEAMS,
        integration_params={
            "action": "create_task",
            "group_id": "test-group-id",
            "planner_id": "test-planner-id",
            "task_title": "New Task",
            "task_description": "This is a new task"
        },
        retry_strategy="exponential",
        max_retries=3
    )
    
    result = await teams_client.execute_task(task_data)
    
    mock_create_task.assert_called_once_with(
        "test-group-id", "test-planner-id", "New Task", "This is a new task"
    )
    mock_send_message.assert_not_called()
    assert result["status"] == "success"
    assert "task_id" in result


@patch('app.integrations.teams.TeamsClient.send_message_to_channel')
@patch('app.integrations.teams.TeamsClient.create_task_in_planner')
async def test_execute_teams_task_invalid_action(mock_create_task, mock_send_message, teams_client):
    """Test executing a Teams task with invalid action."""
    task_data = TaskCreate(
        title="Test Invalid Action",
        description="Try to execute an invalid Teams action",
        task_type=TaskType.TEAMS,
        integration_params={
            "action": "invalid_action",
            "channel_id": "test-channel-id"
        },
        retry_strategy="exponential",
        max_retries=3
    )
    
    with pytest.raises(ValueError, match="Unsupported Teams action: invalid_action"):
        await teams_client.execute_task(task_data)
    
    mock_send_message.assert_not_called()
    mock_create_task.assert_not_called()
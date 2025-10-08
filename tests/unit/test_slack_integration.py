import pytest
import json
import responses
from unittest.mock import patch, MagicMock

from app.integrations.slack import SlackClient


@pytest.fixture
def slack_client():
    """
    Create a Slack client for testing.
    """
    return SlackClient(
        api_token="xoxb-test-token",
        channel="#test-channel"
    )


@responses.activate
def test_post_message(slack_client):
    """
    Test posting a message to a Slack channel.
    """
    # Mock response
    message_response = {
        "ok": True,
        "channel": "C1234567890",
        "ts": "1234567890.123456",
        "message": {
            "text": "Test message",
            "username": "TaskSphere Bot",
            "bot_id": "B12345678",
            "type": "message"
        }
    }
    
    responses.add(
        responses.POST,
        "https://slack.com/api/chat.postMessage",
        json=message_response,
        status=200
    )
    
    # Call the method
    result = slack_client.post_message("Test message")
    
    # Verify the result
    assert result["ok"] is True
    assert "ts" in result
    
    # Check that the request was sent with the correct data
    request = responses.calls[0].request
    request_body = json.loads(request.body)
    assert request_body["text"] == "Test message"
    assert request_body["channel"] == "#test-channel"


@responses.activate
def test_post_message_with_blocks(slack_client):
    """
    Test posting a message with block content to Slack.
    """
    # Define blocks
    blocks = [
        {
            "type": "header",
            "text": {
                "type": "plain_text",
                "text": "Workflow Notification"
            }
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": "*Task completed:* Important task"
            }
        },
        {
            "type": "divider"
        }
    ]
    
    # Mock response
    message_response = {
        "ok": True,
        "channel": "C1234567890",
        "ts": "1234567890.123456",
        "message": {
            "blocks": blocks,
            "username": "TaskSphere Bot",
            "bot_id": "B12345678",
            "type": "message"
        }
    }
    
    responses.add(
        responses.POST,
        "https://slack.com/api/chat.postMessage",
        json=message_response,
        status=200
    )
    
    # Call the method
    result = slack_client.post_message_with_blocks(blocks)
    
    # Verify the result
    assert result["ok"] is True
    
    # Check that the request was sent with the correct data
    request = responses.calls[0].request
    request_body = json.loads(request.body)
    assert "blocks" in request_body
    assert len(request_body["blocks"]) == 3
    assert request_body["blocks"][0]["type"] == "header"


@responses.activate
def test_upload_file(slack_client):
    """
    Test uploading a file to Slack.
    """
    # Mock response
    file_response = {
        "ok": True,
        "file": {
            "id": "F1234567890",
            "name": "test.txt",
            "title": "Test File",
            "mimetype": "text/plain",
            "filetype": "text",
            "size": 100,
            "url_private": "https://slack.com/files/test_user/test.txt"
        }
    }
    
    responses.add(
        responses.POST,
        "https://slack.com/api/files.upload",
        json=file_response,
        status=200
    )
    
    # Create test file content
    file_content = b"This is test file content"
    
    # Call the method
    result = slack_client.upload_file(
        file_content=file_content,
        filename="test.txt",
        title="Test File"
    )
    
    # Verify the result
    assert result["ok"] is True
    assert result["file"]["name"] == "test.txt"
    assert result["file"]["title"] == "Test File"


@responses.activate
def test_get_channel_info(slack_client):
    """
    Test getting information about a Slack channel.
    """
    # Mock response
    channel_response = {
        "ok": True,
        "channel": {
            "id": "C1234567890",
            "name": "test-channel",
            "is_channel": True,
            "is_private": False,
            "is_archived": False,
            "created": 1234567890,
            "creator": "U1234567890",
            "members": ["U1234567890", "U0987654321"]
        }
    }
    
    responses.add(
        responses.GET,
        "https://slack.com/api/conversations.info",
        json=channel_response,
        status=200
    )
    
    # Call the method
    result = slack_client.get_channel_info("#test-channel")
    
    # Verify the result
    assert result["ok"] is True
    assert result["channel"]["name"] == "test-channel"
    assert result["channel"]["id"] == "C1234567890"


@responses.activate
def test_handle_error_response(slack_client):
    """
    Test handling of error responses from Slack API.
    """
    # Mock error response
    error_response = {
        "ok": False,
        "error": "channel_not_found"
    }
    
    responses.add(
        responses.POST,
        "https://slack.com/api/chat.postMessage",
        json=error_response,
        status=200  # Slack returns 200 even for API errors
    )
    
    # Test error handling
    with pytest.raises(Exception, match="Slack API error: channel_not_found"):
        slack_client.post_message("This message should fail")


def test_invalid_token_format():
    """
    Test validation of token format.
    """
    with pytest.raises(ValueError, match="Invalid Slack API token format"):
        SlackClient(api_token="invalid-token", channel="#test-channel")
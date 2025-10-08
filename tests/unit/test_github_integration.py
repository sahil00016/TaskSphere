import pytest
import json
import responses
from unittest.mock import patch, MagicMock

from app.integrations.github import GitHubClient


@pytest.fixture
def github_client():
    """
    Create a GitHub client for testing.
    """
    return GitHubClient(
        access_token="test_token",
        repo_owner="test_owner",
        repo_name="test_repo"
    )


@responses.activate
def test_get_repository_info(github_client):
    """
    Test getting repository information.
    """
    # Mock response
    repo_data = {
        "id": 12345,
        "name": "test_repo",
        "full_name": "test_owner/test_repo",
        "private": False,
        "description": "Test repository",
        "html_url": "https://github.com/test_owner/test_repo"
    }
    
    responses.add(
        responses.GET,
        "https://api.github.com/repos/test_owner/test_repo",
        json=repo_data,
        status=200
    )
    
    # Call the method
    result = github_client.get_repository_info()
    
    # Verify the result
    assert result["id"] == repo_data["id"]
    assert result["name"] == repo_data["name"]
    assert result["full_name"] == repo_data["full_name"]


@responses.activate
def test_list_issues(github_client):
    """
    Test listing issues from a repository.
    """
    # Mock response
    issues_data = [
        {
            "id": 1,
            "number": 101,
            "title": "Test issue 1",
            "state": "open",
            "html_url": "https://github.com/test_owner/test_repo/issues/101"
        },
        {
            "id": 2,
            "number": 102,
            "title": "Test issue 2",
            "state": "closed",
            "html_url": "https://github.com/test_owner/test_repo/issues/102"
        }
    ]
    
    responses.add(
        responses.GET,
        "https://api.github.com/repos/test_owner/test_repo/issues",
        json=issues_data,
        status=200
    )
    
    # Call the method
    result = github_client.list_issues()
    
    # Verify the result
    assert len(result) == 2
    assert result[0]["number"] == issues_data[0]["number"]
    assert result[1]["title"] == issues_data[1]["title"]


@responses.activate
def test_create_issue(github_client):
    """
    Test creating an issue in a repository.
    """
    # Mock response
    issue_data = {
        "id": 3,
        "number": 103,
        "title": "New test issue",
        "body": "This is a test issue body",
        "state": "open",
        "html_url": "https://github.com/test_owner/test_repo/issues/103"
    }
    
    responses.add(
        responses.POST,
        "https://api.github.com/repos/test_owner/test_repo/issues",
        json=issue_data,
        status=201
    )
    
    # Call the method
    result = github_client.create_issue(
        title="New test issue",
        body="This is a test issue body",
        labels=["bug", "priority"]
    )
    
    # Verify the result
    assert result["title"] == issue_data["title"]
    assert result["body"] == issue_data["body"]
    assert result["number"] == issue_data["number"]
    
    # Check that the request was sent with the correct data
    request = responses.calls[0].request
    request_body = json.loads(request.body)
    assert request_body["title"] == "New test issue"
    assert request_body["body"] == "This is a test issue body"
    assert request_body["labels"] == ["bug", "priority"]


@responses.activate
def test_list_pull_requests(github_client):
    """
    Test listing pull requests.
    """
    # Mock response
    prs_data = [
        {
            "id": 1001,
            "number": 201,
            "title": "Test PR 1",
            "state": "open",
            "html_url": "https://github.com/test_owner/test_repo/pull/201",
            "user": {"login": "testuser"}
        },
        {
            "id": 1002,
            "number": 202,
            "title": "Test PR 2",
            "state": "closed",
            "html_url": "https://github.com/test_owner/test_repo/pull/202",
            "user": {"login": "anotheruser"}
        }
    ]
    
    responses.add(
        responses.GET,
        "https://api.github.com/repos/test_owner/test_repo/pulls",
        json=prs_data,
        status=200
    )
    
    # Call the method
    result = github_client.list_pull_requests()
    
    # Verify the result
    assert len(result) == 2
    assert result[0]["number"] == prs_data[0]["number"]
    assert result[1]["title"] == prs_data[1]["title"]


@responses.activate
def test_create_webhook(github_client):
    """
    Test creating a repository webhook.
    """
    # Mock response
    webhook_data = {
        "id": 12345,
        "url": "https://api.github.com/repos/test_owner/test_repo/hooks/12345",
        "config": {
            "url": "https://example.com/webhook",
            "content_type": "json"
        },
        "events": ["push", "pull_request"]
    }
    
    responses.add(
        responses.POST,
        "https://api.github.com/repos/test_owner/test_repo/hooks",
        json=webhook_data,
        status=201
    )
    
    # Call the method
    result = github_client.create_webhook(
        url="https://example.com/webhook",
        events=["push", "pull_request"]
    )
    
    # Verify the result
    assert result["id"] == webhook_data["id"]
    assert result["config"]["url"] == webhook_data["config"]["url"]
    
    # Check that the request was sent with the correct data
    request = responses.calls[0].request
    request_body = json.loads(request.body)
    assert request_body["config"]["url"] == "https://example.com/webhook"
    assert request_body["events"] == ["push", "pull_request"]


def test_handle_rate_limiting(github_client):
    """
    Test handling of GitHub API rate limiting.
    """
    # Create a mock response with rate limit headers
    mock_response = MagicMock()
    mock_response.headers = {
        "X-RateLimit-Limit": "60",
        "X-RateLimit-Remaining": "0",
        "X-RateLimit-Reset": "1609459200"  # Some time in the future
    }
    mock_response.status_code = 403
    mock_response.json.return_value = {"message": "API rate limit exceeded"}
    
    # Patch the requests session to return our mock response
    with patch("requests.Session.get", return_value=mock_response):
        # Test the rate limiting handling
        with pytest.raises(Exception, match="GitHub API rate limit exceeded"):
            github_client.get_repository_info()
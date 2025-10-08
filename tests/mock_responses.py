"""
Mock API responses for external service integrations.
Used for testing to avoid actual API calls during tests.
"""

# GitHub API mock responses
GITHUB_REPOSITORY_RESPONSE = {
    "id": 12345678,
    "name": "example-repo",
    "full_name": "example-org/example-repo",
    "private": False,
    "description": "An example repository for testing",
    "fork": False,
    "created_at": "2023-01-01T00:00:00Z",
    "updated_at": "2023-01-15T00:00:00Z",
    "pushed_at": "2023-01-20T00:00:00Z",
    "git_url": "git://github.com/example-org/example-repo.git",
    "ssh_url": "git@github.com:example-org/example-repo.git",
    "clone_url": "https://github.com/example-org/example-repo.git",
    "size": 1024,
    "stargazers_count": 10,
    "watchers_count": 10,
    "language": "Python",
    "has_issues": True,
    "has_projects": True,
    "has_downloads": True,
    "has_wiki": True,
    "has_pages": False,
    "forks_count": 5,
    "open_issues_count": 2,
    "forks": 5,
    "open_issues": 2,
    "watchers": 10,
    "default_branch": "main"
}

GITHUB_ISSUES_RESPONSE = [
    {
        "id": 1234567890,
        "node_id": "MDU6SXNzdWUxMjM0NTY3ODkw",
        "url": "https://api.github.com/repos/example-org/example-repo/issues/1",
        "number": 1,
        "title": "Test Issue 1",
        "state": "open",
        "locked": False,
        "assignee": None,
        "user": {
            "login": "testuser",
            "id": 12345,
            "type": "User"
        },
        "labels": [
            {
                "id": 123456789,
                "name": "bug",
                "color": "d73a4a"
            }
        ],
        "body": "This is a test issue",
        "created_at": "2023-01-01T00:00:00Z",
        "updated_at": "2023-01-01T00:00:00Z",
        "closed_at": None
    },
    {
        "id": 1234567891,
        "node_id": "MDU6SXNzdWUxMjM0NTY3ODkx",
        "url": "https://api.github.com/repos/example-org/example-repo/issues/2",
        "number": 2,
        "title": "Test Issue 2",
        "state": "closed",
        "locked": False,
        "assignee": {
            "login": "assignee",
            "id": 54321,
            "type": "User"
        },
        "user": {
            "login": "testuser",
            "id": 12345,
            "type": "User"
        },
        "labels": [],
        "body": "This is another test issue",
        "created_at": "2023-01-02T00:00:00Z",
        "updated_at": "2023-01-03T00:00:00Z",
        "closed_at": "2023-01-03T00:00:00Z"
    }
]

# Slack API mock responses
SLACK_POST_MESSAGE_RESPONSE = {
    "ok": True,
    "channel": "C1234567890",
    "ts": "1234567890.123456",
    "message": {
        "text": "Hello, world!",
        "username": "TaskSphere Bot",
        "bot_id": "B12345678",
        "type": "message",
        "subtype": "bot_message",
        "ts": "1234567890.123456"
    }
}

SLACK_FILE_UPLOAD_RESPONSE = {
    "ok": True,
    "file": {
        "id": "F1234567890",
        "created": 1234567890,
        "timestamp": 1234567890,
        "name": "test.txt",
        "title": "Test File",
        "mimetype": "text/plain",
        "filetype": "text",
        "pretty_type": "Plain Text",
        "user": "U12345678",
        "editable": True,
        "size": 100,
        "mode": "hosted",
        "is_external": False,
        "external_type": "",
        "is_public": True,
        "public_url_shared": False,
        "display_as_bot": False,
        "username": "",
        "url_private": "https://files.slack.com/files-pri/T1234567890-F1234567890/test.txt",
        "url_private_download": "https://files.slack.com/files-pri/T1234567890-F1234567890/download/test.txt",
        "permalink": "https://example.slack.com/files/U12345678/F1234567890/test.txt",
        "permalink_public": "https://slack-files.com/T1234567890-F1234567890-abc123",
        "channels": ["C1234567890"],
        "groups": [],
        "ims": [],
        "comments_count": 0
    }
}

# Google Sheets API mock responses
GOOGLE_SHEETS_SPREADSHEET_RESPONSE = {
    "spreadsheetId": "1ABC123def456_789XYZ",
    "properties": {
        "title": "Test Spreadsheet",
        "locale": "en_US",
        "timeZone": "America/Los_Angeles"
    },
    "sheets": [
        {
            "properties": {
                "sheetId": 0,
                "title": "Sheet1",
                "index": 0,
                "sheetType": "GRID",
                "gridProperties": {
                    "rowCount": 1000,
                    "columnCount": 26
                }
            }
        },
        {
            "properties": {
                "sheetId": 1,
                "title": "Sheet2",
                "index": 1,
                "sheetType": "GRID",
                "gridProperties": {
                    "rowCount": 1000,
                    "columnCount": 26
                }
            }
        }
    ]
}

GOOGLE_SHEETS_VALUES_RESPONSE = {
    "range": "Sheet1!A1:C3",
    "majorDimension": "ROWS",
    "values": [
        ["Header 1", "Header 2", "Header 3"],
        ["Value 1", "Value 2", "Value 3"],
        ["Value 4", "Value 5", "Value 6"]
    ]
}

# HTTP response mocks for webhook tasks
HTTP_SUCCESS_RESPONSE = {
    "status_code": 200,
    "headers": {
        "Content-Type": "application/json"
    },
    "content": {
        "success": True,
        "message": "Request processed successfully"
    }
}

HTTP_ERROR_RESPONSE = {
    "status_code": 500,
    "headers": {
        "Content-Type": "application/json"
    },
    "content": {
        "success": False,
        "error": "Internal server error"
    }
}

# Authentication response mocks
AUTH_LOGIN_SUCCESS = {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "user": {
        "id": "00000000-0000-0000-0000-000000000000",
        "email": "test@example.com",
        "name": "Test User",
        "is_active": True,
        "org_id": "00000000-0000-0000-0000-000000000000"
    }
}

AUTH_LOGIN_FAILED = {
    "detail": "Incorrect email or password"
}

# Database error mocks
DB_DUPLICATE_KEY_ERROR = {
    "detail": "Key (email)=(test@example.com) already exists."
}

DB_FOREIGN_KEY_ERROR = {
    "detail": "Foreign key violation"
}

# Common API error responses
API_VALIDATION_ERROR = {
    "detail": [
        {
            "loc": ["body", "email"],
            "msg": "field required",
            "type": "value_error.missing"
        }
    ]
}

API_NOT_FOUND_ERROR = {
    "detail": "Resource not found"
}

API_FORBIDDEN_ERROR = {
    "detail": "Not enough permissions"
}

API_UNAUTHORIZED_ERROR = {
    "detail": "Not authenticated"
}
import json
import os
import pytest
from typing import Dict, Any


@pytest.fixture(scope="function")
def github_mock_responses() -> Dict[str, Any]:
    """
    Mock GitHub API responses.
    """
    return {
        "create_issue": {
            "id": 1,
            "node_id": "MDU6SXNzdWUx",
            "url": "https://api.github.com/repos/octocat/Hello-World/issues/1347",
            "html_url": "https://github.com/octocat/Hello-World/issues/1347",
            "number": 1347,
            "state": "open",
            "title": "Test Issue",
            "body": "This is a test issue created by TaskSphere",
            "labels": [
                {
                    "id": 208045946,
                    "node_id": "MDU6TGFiZWwyMDgwNDU5NDY=",
                    "url": "https://api.github.com/repos/octocat/Hello-World/labels/bug",
                    "name": "bug",
                    "description": "Something isn't working",
                    "color": "f29513",
                    "default": True
                }
            ],
            "created_at": "2023-01-01T00:00:00Z",
            "updated_at": "2023-01-01T00:00:00Z"
        },
        "get_issues": [
            {
                "id": 1,
                "node_id": "MDU6SXNzdWUx",
                "url": "https://api.github.com/repos/octocat/Hello-World/issues/1347",
                "html_url": "https://github.com/octocat/Hello-World/issues/1347",
                "number": 1347,
                "state": "open",
                "title": "Test Issue 1",
                "body": "This is a test issue created by TaskSphere",
                "created_at": "2023-01-01T00:00:00Z",
                "updated_at": "2023-01-01T00:00:00Z"
            },
            {
                "id": 2,
                "node_id": "MDU6SXNzdWUy",
                "url": "https://api.github.com/repos/octocat/Hello-World/issues/1348",
                "html_url": "https://github.com/octocat/Hello-World/issues/1348",
                "number": 1348,
                "state": "open",
                "title": "Test Issue 2",
                "body": "This is another test issue created by TaskSphere",
                "created_at": "2023-01-02T00:00:00Z",
                "updated_at": "2023-01-02T00:00:00Z"
            }
        ],
        "create_comment": {
            "id": 1,
            "node_id": "MDEyOklzc3VlQ29tbWVudDE=",
            "url": "https://api.github.com/repos/octocat/Hello-World/issues/comments/1",
            "html_url": "https://github.com/octocat/Hello-World/issues/1347#issuecomment-1",
            "body": "This is a test comment created by TaskSphere",
            "created_at": "2023-01-01T00:00:00Z",
            "updated_at": "2023-01-01T00:00:00Z"
        }
    }


@pytest.fixture(scope="function")
def slack_mock_responses() -> Dict[str, Any]:
    """
    Mock Slack API responses.
    """
    return {
        "send_message": {
            "ok": True,
            "channel": "C1234567890",
            "ts": "1503435956.000247",
            "message": {
                "text": "Test message from TaskSphere",
                "username": "TaskSphere",
                "bot_id": "B1234567890",
                "attachments": [],
                "type": "message",
                "subtype": "bot_message",
                "ts": "1503435956.000247"
            }
        },
        "send_webhook": {
            "ok": True,
            "status": 200
        },
        "get_channel_list": {
            "ok": True,
            "channels": [
                {
                    "id": "C1234567890",
                    "name": "general",
                    "is_channel": True,
                    "is_group": False,
                    "is_im": False,
                    "created": 1449252889,
                    "creator": "U012A3CDE",
                    "is_archived": False,
                    "is_general": True,
                    "unlinked": 0,
                    "name_normalized": "general",
                    "is_shared": False,
                    "is_org_shared": False,
                    "is_pending_ext_shared": False,
                    "pending_shared": [],
                    "num_members": 4
                }
            ]
        }
    }


@pytest.fixture(scope="function")
def google_sheets_mock_responses() -> Dict[str, Any]:
    """
    Mock Google Sheets API responses.
    """
    return {
        "create_spreadsheet": {
            "spreadsheetId": "1qpyC0XzvTcKT6EISywvqESX3A0MwQoFDE8p-Bll4hps",
            "properties": {
                "title": "Test Spreadsheet",
                "locale": "en_US",
                "autoRecalc": "ON_CHANGE",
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
                }
            ]
        },
        "get_spreadsheet": {
            "spreadsheetId": "1qpyC0XzvTcKT6EISywvqESX3A0MwQoFDE8p-Bll4hps",
            "properties": {
                "title": "Test Spreadsheet",
                "locale": "en_US",
                "autoRecalc": "ON_CHANGE",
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
                }
            ]
        },
        "add_sheet": {
            "spreadsheetId": "1qpyC0XzvTcKT6EISywvqESX3A0MwQoFDE8p-Bll4hps",
            "replies": [
                {
                    "addSheet": {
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
                }
            ]
        },
        "append_values": {
            "spreadsheetId": "1qpyC0XzvTcKT6EISywvqESX3A0MwQoFDE8p-Bll4hps",
            "tableRange": "Sheet1!A1:C1",
            "updates": {
                "spreadsheetId": "1qpyC0XzvTcKT6EISywvqESX3A0MwQoFDE8p-Bll4hps",
                "updatedRange": "Sheet1!A2:C2",
                "updatedRows": 1,
                "updatedColumns": 3,
                "updatedCells": 3
            }
        },
        "get_values": {
            "range": "Sheet1!A1:C2",
            "majorDimension": "ROWS",
            "values": [
                ["Header1", "Header2", "Header3"],
                ["Value1", "Value2", "Value3"]
            ]
        },
        "update_values": {
            "spreadsheetId": "1qpyC0XzvTcKT6EISywvqESX3A0MwQoFDE8p-Bll4hps",
            "updatedRange": "Sheet1!A1:C1",
            "updatedRows": 1,
            "updatedColumns": 3,
            "updatedCells": 3
        }
    }
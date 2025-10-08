import pytest
import json
import responses
from unittest.mock import patch, MagicMock

from app.integrations.google_sheets import GoogleSheetsClient


@pytest.fixture
def google_sheets_client():
    """
    Create a Google Sheets client for testing.
    """
    credentials = {
        "token": "test_token",
        "refresh_token": "test_refresh_token",
        "client_id": "test_client_id",
        "client_secret": "test_client_secret"
    }
    
    return GoogleSheetsClient(
        credentials=credentials,
        spreadsheet_id="1ABC123def456_789XYZ"
    )


@patch("app.integrations.google_sheets.build")
def test_initialization(mock_build, google_sheets_client):
    """
    Test proper initialization of the Google Sheets client.
    """
    # Verify that the service was created
    mock_build.assert_called_once_with(
        "sheets", "v4", credentials=pytest.approx(anything())
    )
    
    assert google_sheets_client.spreadsheet_id == "1ABC123def456_789XYZ"


@patch("app.integrations.google_sheets.GoogleSheetsClient._get_service")
def test_get_spreadsheet_info(mock_get_service, google_sheets_client):
    """
    Test getting spreadsheet information.
    """
    # Create mock response
    mock_sheets_service = MagicMock()
    mock_spreadsheet = {
        "spreadsheetId": "1ABC123def456_789XYZ",
        "properties": {
            "title": "Test Spreadsheet"
        },
        "sheets": [
            {
                "properties": {
                    "sheetId": 0,
                    "title": "Sheet1"
                }
            },
            {
                "properties": {
                    "sheetId": 1,
                    "title": "Sheet2"
                }
            }
        ]
    }
    
    # Configure the mock
    mock_get_service.return_value.spreadsheets().get().execute.return_value = mock_spreadsheet
    
    # Call the method
    result = google_sheets_client.get_spreadsheet_info()
    
    # Verify the result
    assert result["spreadsheetId"] == "1ABC123def456_789XYZ"
    assert result["properties"]["title"] == "Test Spreadsheet"
    assert len(result["sheets"]) == 2
    assert result["sheets"][0]["properties"]["title"] == "Sheet1"


@patch("app.integrations.google_sheets.GoogleSheetsClient._get_service")
def test_get_values(mock_get_service, google_sheets_client):
    """
    Test getting values from a spreadsheet.
    """
    # Create mock response
    mock_values_response = {
        "range": "Sheet1!A1:C3",
        "majorDimension": "ROWS",
        "values": [
            ["Header 1", "Header 2", "Header 3"],
            ["Value 1", "Value 2", "Value 3"],
            ["Value 4", "Value 5", "Value 6"]
        ]
    }
    
    # Configure the mock
    mock_get_service.return_value.spreadsheets().values().get().execute.return_value = mock_values_response
    
    # Call the method
    result = google_sheets_client.get_values("Sheet1!A1:C3")
    
    # Verify the result
    assert result["range"] == "Sheet1!A1:C3"
    assert len(result["values"]) == 3
    assert result["values"][0][0] == "Header 1"
    assert result["values"][1][1] == "Value 2"
    assert result["values"][2][2] == "Value 6"


@patch("app.integrations.google_sheets.GoogleSheetsClient._get_service")
def test_update_values(mock_get_service, google_sheets_client):
    """
    Test updating values in a spreadsheet.
    """
    # Create mock response
    mock_update_response = {
        "spreadsheetId": "1ABC123def456_789XYZ",
        "updatedRange": "Sheet1!A1:B2",
        "updatedRows": 2,
        "updatedColumns": 2,
        "updatedCells": 4
    }
    
    # Configure the mock
    mock_get_service.return_value.spreadsheets().values().update().execute.return_value = mock_update_response
    
    # Values to update
    values = [
        ["New Value 1", "New Value 2"],
        ["New Value 3", "New Value 4"]
    ]
    
    # Call the method
    result = google_sheets_client.update_values("Sheet1!A1:B2", values)
    
    # Verify the result
    assert result["updatedRange"] == "Sheet1!A1:B2"
    assert result["updatedRows"] == 2
    assert result["updatedColumns"] == 2
    assert result["updatedCells"] == 4
    
    # Verify that the correct body was sent
    mock_get_service.return_value.spreadsheets().values().update.assert_called_once_with(
        spreadsheetId="1ABC123def456_789XYZ",
        range="Sheet1!A1:B2",
        valueInputOption="USER_ENTERED",
        body={"values": values}
    )


@patch("app.integrations.google_sheets.GoogleSheetsClient._get_service")
def test_append_values(mock_get_service, google_sheets_client):
    """
    Test appending values to a spreadsheet.
    """
    # Create mock response
    mock_append_response = {
        "spreadsheetId": "1ABC123def456_789XYZ",
        "updates": {
            "spreadsheetId": "1ABC123def456_789XYZ",
            "updatedRange": "Sheet1!A4:B5",
            "updatedRows": 2,
            "updatedColumns": 2,
            "updatedCells": 4
        }
    }
    
    # Configure the mock
    mock_get_service.return_value.spreadsheets().values().append().execute.return_value = mock_append_response
    
    # Values to append
    values = [
        ["Appended 1", "Appended 2"],
        ["Appended 3", "Appended 4"]
    ]
    
    # Call the method
    result = google_sheets_client.append_values("Sheet1!A:B", values)
    
    # Verify the result
    assert result["updates"]["updatedRange"] == "Sheet1!A4:B5"
    assert result["updates"]["updatedRows"] == 2
    assert result["updates"]["updatedCells"] == 4
    
    # Verify that the correct body was sent
    mock_get_service.return_value.spreadsheets().values().append.assert_called_once_with(
        spreadsheetId="1ABC123def456_789XYZ",
        range="Sheet1!A:B",
        valueInputOption="USER_ENTERED",
        insertDataOption="INSERT_ROWS",
        body={"values": values}
    )


@patch("app.integrations.google_sheets.GoogleSheetsClient._get_service")
def test_create_sheet(mock_get_service, google_sheets_client):
    """
    Test creating a new sheet in a spreadsheet.
    """
    # Create mock response
    mock_batch_update_response = {
        "spreadsheetId": "1ABC123def456_789XYZ",
        "replies": [
            {
                "addSheet": {
                    "properties": {
                        "sheetId": 2,
                        "title": "NewSheet",
                        "index": 2
                    }
                }
            }
        ]
    }
    
    # Configure the mock
    mock_get_service.return_value.spreadsheets().batchUpdate().execute.return_value = mock_batch_update_response
    
    # Call the method
    result = google_sheets_client.create_sheet("NewSheet")
    
    # Verify the result
    assert result["replies"][0]["addSheet"]["properties"]["title"] == "NewSheet"
    assert result["replies"][0]["addSheet"]["properties"]["sheetId"] == 2


@patch("app.integrations.google_sheets.GoogleSheetsClient._get_service")
def test_handle_api_errors(mock_get_service, google_sheets_client):
    """
    Test handling of Google Sheets API errors.
    """
    # Configure the mock to raise an exception
    error = MagicMock()
    error.reason = "API quota exceeded"
    mock_get_service.return_value.spreadsheets().values().get().execute.side_effect = error
    
    # Test error handling
    with pytest.raises(Exception, match="Google Sheets API error: API quota exceeded"):
        google_sheets_client.get_values("Sheet1!A1:C3")
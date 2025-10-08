from typing import Dict, Any, List, Optional, Union
import json
import os

import httpx
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build


class GoogleSheetsClient:
    """
    Client for interacting with the Google Sheets API.
    """
    
    def __init__(self, credentials_json: Union[str, Dict] = None):
        """
        Initialize the Google Sheets client.
        
        Args:
            credentials_json: Service account JSON credentials as string or dict
        """
        self.scopes = ['https://www.googleapis.com/auth/spreadsheets']
        self.credentials = self._get_credentials(credentials_json)
        self.service = build('sheets', 'v4', credentials=self.credentials)
        
    def _get_credentials(self, credentials_json: Union[str, Dict] = None) -> Credentials:
        """
        Get Google API credentials.
        """
        if not credentials_json:
            return None
            
        # If credentials_json is a string, parse it as JSON
        if isinstance(credentials_json, str):
            try:
                credentials_dict = json.loads(credentials_json)
            except json.JSONDecodeError:
                # Assume it's a file path
                if os.path.exists(credentials_json):
                    with open(credentials_json, 'r') as f:
                        credentials_dict = json.load(f)
                else:
                    raise ValueError(f"Invalid credentials JSON or file path: {credentials_json}")
        else:
            credentials_dict = credentials_json
            
        return Credentials.from_service_account_info(
            credentials_dict, scopes=self.scopes
        )
    
    def create_spreadsheet(self, title: str) -> Dict:
        """
        Create a new Google Spreadsheet.
        """
        sheet = self.service.spreadsheets()
        spreadsheet = {
            'properties': {
                'title': title
            }
        }
        
        return sheet.create(body=spreadsheet).execute()
    
    def get_spreadsheet(self, spreadsheet_id: str) -> Dict:
        """
        Get a Google Spreadsheet by ID.
        """
        return self.service.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
    
    def add_sheet(self, spreadsheet_id: str, title: str) -> Dict:
        """
        Add a new sheet to an existing spreadsheet.
        """
        request = {
            'addSheet': {
                'properties': {
                    'title': title
                }
            }
        }
        
        return self.service.spreadsheets().batchUpdate(
            spreadsheetId=spreadsheet_id,
            body={'requests': [request]}
        ).execute()
    
    def append_values(
        self, spreadsheet_id: str, range_name: str, values: List[List[Any]]
    ) -> Dict:
        """
        Append values to a Google Spreadsheet.
        """
        body = {
            'values': values
        }
        
        return self.service.spreadsheets().values().append(
            spreadsheetId=spreadsheet_id,
            range=range_name,
            valueInputOption='USER_ENTERED',
            insertDataOption='INSERT_ROWS',
            body=body
        ).execute()
    
    def get_values(self, spreadsheet_id: str, range_name: str) -> Dict:
        """
        Get values from a Google Spreadsheet.
        """
        return self.service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id,
            range=range_name
        ).execute()
    
    def update_values(
        self, spreadsheet_id: str, range_name: str, values: List[List[Any]]
    ) -> Dict:
        """
        Update values in a Google Spreadsheet.
        """
        body = {
            'values': values
        }
        
        return self.service.spreadsheets().values().update(
            spreadsheetId=spreadsheet_id,
            range=range_name,
            valueInputOption='USER_ENTERED',
            body=body
        ).execute()


def create_google_sheets_client(credentials_json: Union[str, Dict] = None) -> GoogleSheetsClient:
    """
    Create a Google Sheets client instance.
    """
    return GoogleSheetsClient(credentials_json=credentials_json)
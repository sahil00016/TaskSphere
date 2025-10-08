from typing import Dict, Any, Optional, List
import httpx
from urllib.parse import urlencode
import json

from app.core.config import settings
from app.integrations.base import IntegrationClient


class TeamsClient(IntegrationClient):
    """
    Client for interacting with the Microsoft Teams API via Microsoft Graph.
    """
    
    def __init__(self, 
                 access_token: Optional[str] = None, 
                 client_id: Optional[str] = None,
                 client_secret: Optional[str] = None,
                 tenant_id: Optional[str] = None):
        """
        Initialize the Microsoft Teams client.
        
        Args:
            access_token: OAuth access token
            client_id: Microsoft OAuth client ID
            client_secret: Microsoft OAuth client secret
            tenant_id: Microsoft tenant ID
        """
        self.api_url = "https://graph.microsoft.com/v1.0"
        self.auth_url = "https://login.microsoftonline.com"
        self.access_token = access_token
        
        # Get client credentials from parameters or settings
        self.client_id = client_id or settings.MS_TEAMS_CLIENT_ID
        self.client_secret = client_secret or settings.MS_TEAMS_CLIENT_SECRET
        self.tenant_id = tenant_id or settings.MS_TEAMS_TENANT_ID
        
        self.headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": f"TaskSphere/{settings.PROJECT_NAME}",
        }
        
        if access_token:
            self.headers["Authorization"] = f"Bearer {access_token}"

    async def _make_request(
        self, method: str, endpoint: str, params: Dict = None, data: Dict = None
    ) -> Dict:
        """
        Make an HTTP request to the Microsoft Graph API.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint
            params: Query parameters
            data: JSON body data
            
        Returns:
            API response as a dictionary
        """
        url = f"{self.api_url}{endpoint}"
        
        async with httpx.AsyncClient() as client:
            response = await client.request(
                method=method,
                url=url,
                params=params,
                json=data,
                headers=self.headers,
                timeout=30.0
            )
            
            # Handle errors
            response.raise_for_status()
            
            # Return JSON response
            return response.json()
    
    def get_auth_url(self, redirect_uri: str, scope: str = "https://graph.microsoft.com/.default") -> str:
        """
        Get the OAuth authorization URL for Microsoft Teams.
        
        Args:
            redirect_uri: Callback URL after authorization
            scope: Microsoft Graph API scopes
            
        Returns:
            Authorization URL string
        """
        params = {
            "client_id": self.client_id,
            "response_type": "code",
            "redirect_uri": redirect_uri,
            "scope": scope,
            "response_mode": "query"
        }
        
        return f"{self.auth_url}/{self.tenant_id}/oauth2/v2.0/authorize?{urlencode(params)}"
    
    async def exchange_code_for_token(self, code: str, redirect_uri: str) -> Dict:
        """
        Exchange an authorization code for an access token.
        
        Args:
            code: Authorization code from the OAuth flow
            redirect_uri: Callback URL used during authorization
            
        Returns:
            Token information including access_token and refresh_token
        """
        data = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "code": code,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.auth_url}/{self.tenant_id}/oauth2/v2.0/token",
                data=data,
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            
            # Handle errors
            response.raise_for_status()
            
            # Return token information
            return response.json()
    
    async def _get_access_token(self) -> str:
        """
        Get an access token using client credentials flow.
        
        Returns:
            Access token string
        """
        if not self.client_id or not self.client_secret or not self.tenant_id:
            raise ValueError("Missing required credentials for Teams authentication")
            
        token_url = f"{self.auth_url}/{self.tenant_id}/oauth2/v2.0/token"
        
        data = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "scope": "https://graph.microsoft.com/.default",
            "grant_type": "client_credentials"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                token_url,
                data=data,
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            
            if response.status_code != 200:
                error = response.json() if response.content else {"error": "Unknown error"}
                raise ValueError(f"Failed to get access token: {error}")
                
            token_data = response.json()
            self.access_token = token_data.get("access_token")
            self.headers["Authorization"] = f"Bearer {self.access_token}"
            
            return self.access_token
    
    async def refresh_access_token(self, refresh_token: str) -> Dict:
        """
        Refresh an expired access token.
        
        Args:
            refresh_token: Refresh token from previous authentication
            
        Returns:
            Updated token information
        """
        data = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "refresh_token": refresh_token,
            "grant_type": "refresh_token"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.auth_url}/{self.tenant_id}/oauth2/v2.0/token",
                data=data,
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            
            # Handle errors
            response.raise_for_status()
            
            # Return token information
            return response.json()
    
    # Teams-specific methods
    
    async def send_message_to_channel(self, channel_id: str, message: str) -> Dict:
        """
        Send a message to a Teams channel.
        
        Args:
            channel_id: Channel ID (in the format 19:xxx@thread.tacv2)
            message: Message content
            
        Returns:
            Message information
        """
        # Ensure we have an access token
        if not self.access_token:
            await self._get_access_token()
            
        # Extract team and channel from channel_id if needed
        # Some channel IDs are in format 19:xxx@thread.tacv2
        channel_parts = channel_id.split("@")
        if len(channel_parts) > 1 and "thread" in channel_parts[1]:
            # This is already a channel ID, use it directly
            endpoint = f"/teams/getAllMessages"
            data = {
                "chatId": channel_id,
                "body": {
                    "content": message,
                    "contentType": "text"  # Can be "text" or "html"
                }
            }
        else:
            # If we have separate team_id and channel_id
            team_id = channel_id.split('/')[0] if '/' in channel_id else None
            real_channel_id = channel_id.split('/')[1] if '/' in channel_id else channel_id
            
            if team_id:
                endpoint = f"/teams/{team_id}/channels/{real_channel_id}/messages"
            else:
                endpoint = f"/chats/{channel_id}/messages"
                
            data = {
                "body": {
                    "content": message,
                    "contentType": "text"  # Can be "text" or "html"
                }
            }
        
        return await self._make_request("POST", endpoint, data=data)
        
    async def send_message(self, team_id: str, channel_id: str, message: str) -> Dict:
        """
        Send a message to a Teams channel.
        
        Args:
            team_id: Teams team ID
            channel_id: Channel ID
            message: Message content
            
        Returns:
            Message information
        """
        endpoint = f"/teams/{team_id}/channels/{channel_id}/messages"
        data = {
            "body": {
                "content": message,
                "contentType": "text"  # Can be "text" or "html"
            }
        }
        
        return await self._make_request("POST", endpoint, data=data)
    
    async def get_teams(self) -> List[Dict]:
        """
        Get all teams the authenticated user is a member of.
        
        Returns:
            List of teams
        """
        endpoint = "/me/joinedTeams"
        response = await self._make_request("GET", endpoint)
        return response.get("value", [])
    
    async def get_channels(self, team_id: str) -> List[Dict]:
        """
        Get all channels in a team.
        
        Args:
            team_id: Teams team ID
            
        Returns:
            List of channels
        """
        endpoint = f"/teams/{team_id}/channels"
        response = await self._make_request("GET", endpoint)
        return response.get("value", [])
    
    async def create_task_in_planner(self, group_id: str, planner_id: str, title: str, description: str = None) -> Dict:
        """
        Create a task in Microsoft Planner.
        
        Args:
            group_id: Teams/Microsoft 365 group ID
            planner_id: Planner/Plan ID
            title: Title of the task
            description: Description of the task
            
        Returns:
            Task information
        """
        # Ensure we have an access token
        if not self.access_token:
            await self._get_access_token()
            
        # Create a task in the plan
        task_endpoint = "/planner/tasks"
        task_data = {
            "planId": planner_id,
            "bucketId": "", # Will use the default bucket
            "title": title,
            "assignments": {},
            "details": {
                "description": description or ""
            }
        }
        
        return await self._make_request("POST", task_endpoint, data=task_data)
    
    async def create_task(self, team_id: str, task_title: str, task_description: str = None) -> Dict:
        """
        Create a task in Microsoft Planner.
        
        Args:
            team_id: Teams team ID (used to find associated plan)
            task_title: Title of the task
            task_description: Description of the task
            
        Returns:
            Task information
        """
        # First, get the planner plan for this team
        endpoint = f"/groups/{team_id}/planner/plans"
        response = await self._make_request("GET", endpoint)
        plans = response.get("value", [])
        
        if not plans:
            raise ValueError(f"No planner plans found for team {team_id}")
        
        plan_id = plans[0]["id"]
        
        # Then create a task in the plan
        task_endpoint = "/planner/tasks"
        task_data = {
            "planId": plan_id,
            "title": task_title,
            "details": {
                "description": task_description or ""
            }
        }
        
        return await self._make_request("POST", task_endpoint, data=task_data)
    
    async def execute_task(self, task_data: Any) -> Dict[str, Any]:
        """
        Execute a task in Microsoft Teams based on the workflow task data.
        
        This method handles routing task execution to the appropriate method
        based on the action specified in the task parameters.
        
        Args:
            task_data: TaskCreate object with integration_params containing:
                - action: The Teams action to perform ('send_message' or 'create_task')
                - Additional parameters based on the action
                
        Returns:
            Dictionary with the result of the operation
        """
        # Ensure we have an access token
        if not self.access_token:
            await self._get_access_token()
        
        # Get task parameters
        params = task_data.integration_params
        action = params.get("action")
        
        if not action:
            raise ValueError("Missing required 'action' parameter in task data")
        
        # Route to appropriate method based on action
        if action == "send_message":
            channel_id = params.get("channel_id")
            message = params.get("message")
            
            if not channel_id or not message:
                raise ValueError("Missing required parameters for 'send_message' action")
                
            result = await self.send_message_to_channel(channel_id, message)
            return {"status": "success", "action": "send_message", "result": result}
            
        elif action == "create_task":
            group_id = params.get("group_id")
            planner_id = params.get("planner_id")
            task_title = params.get("task_title")
            task_description = params.get("task_description", "")
            
            if not group_id or not planner_id or not task_title:
                raise ValueError("Missing required parameters for 'create_task' action")
                
            result = await self.create_task_in_planner(
                group_id, planner_id, task_title, task_description
            )
            return {"status": "success", "action": "create_task", "result": result}
            
        else:
            raise ValueError(f"Unsupported Teams action: {action}")


def create_teams_client(
    access_token: Optional[str] = None,
    client_id: Optional[str] = None,
    client_secret: Optional[str] = None,
    tenant_id: Optional[str] = None
) -> TeamsClient:
    """
    Create a Microsoft Teams client.
    
    Args:
        access_token: OAuth access token
        client_id: Microsoft OAuth client ID
        client_secret: Microsoft OAuth client secret
        tenant_id: Microsoft tenant ID
        
    Returns:
        TeamsClient instance
    """
    return TeamsClient(
        access_token=access_token,
        client_id=client_id,
        client_secret=client_secret,
        tenant_id=tenant_id
    )
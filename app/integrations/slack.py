from typing import Dict, Any, List, Optional

import httpx


class SlackClient:
    """
    Client for interacting with the Slack API.
    """
    
    def __init__(self, bot_token: str = None, webhook_url: str = None):
        """
        Initialize the Slack client.
        """
        self.bot_token = bot_token
        self.webhook_url = webhook_url
        self.api_url = "https://slack.com/api"
        self.headers = {
            "Content-Type": "application/json; charset=utf-8",
        }
        
        if bot_token:
            self.headers["Authorization"] = f"Bearer {bot_token}"
    
    async def _make_request(
        self, method: str, endpoint: str, params: Dict = None, data: Dict = None
    ) -> Dict:
        """
        Make an HTTP request to the Slack API.
        """
        url = f"{self.api_url}/{endpoint}"
        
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
    
    async def send_message(
        self,
        channel: str,
        text: str,
        attachments: List[Dict] = None,
        blocks: List[Dict] = None,
    ) -> Dict:
        """
        Send a message to a Slack channel.
        """
        data = {
            "channel": channel,
            "text": text,
        }
        
        if attachments:
            data["attachments"] = attachments
            
        if blocks:
            data["blocks"] = blocks
            
        return await self._make_request("POST", "chat.postMessage", data=data)
    
    async def send_webhook(
        self,
        text: str,
        attachments: List[Dict] = None,
        blocks: List[Dict] = None,
    ) -> Dict:
        """
        Send a message using a webhook URL.
        """
        if not self.webhook_url:
            raise ValueError("Webhook URL not provided")
            
        data = {
            "text": text,
        }
        
        if attachments:
            data["attachments"] = attachments
            
        if blocks:
            data["blocks"] = blocks
            
        async with httpx.AsyncClient() as client:
            response = await client.post(
                url=self.webhook_url,
                json=data,
                timeout=30.0
            )
            
            # Handle errors
            response.raise_for_status()
            
            # Return status
            return {"ok": True, "status": response.status_code}
    
    async def get_channel_list(self) -> List[Dict]:
        """
        Get a list of all channels in the workspace.
        """
        result = await self._make_request("GET", "conversations.list")
        return result.get("channels", [])


def create_slack_client(bot_token: str = None, webhook_url: str = None) -> SlackClient:
    """
    Create a Slack client instance.
    """
    return SlackClient(bot_token=bot_token, webhook_url=webhook_url)
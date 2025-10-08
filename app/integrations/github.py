from typing import Dict, Any, List, Optional

import httpx

from app.core.config import settings


class GitHubClient:
    """
    Client for interacting with the GitHub API.
    """
    
    def __init__(self, access_token: str = None, api_url: str = "https://api.github.com"):
        """
        Initialize the GitHub client.
        """
        self.api_url = api_url
        self.access_token = access_token
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": f"TaskSphere/{settings.PROJECT_NAME}",
        }
        
        if access_token:
            self.headers["Authorization"] = f"token {access_token}"
    
    async def _make_request(
        self, method: str, endpoint: str, params: Dict = None, data: Dict = None
    ) -> Dict:
        """
        Make an HTTP request to the GitHub API.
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
    
    async def get_repo(self, owner: str, repo: str) -> Dict:
        """
        Get repository details.
        """
        return await self._make_request("GET", f"/repos/{owner}/{repo}")
    
    async def create_issue(
        self, owner: str, repo: str, title: str, body: str = None, labels: List[str] = None
    ) -> Dict:
        """
        Create a new issue in a repository.
        """
        data = {
            "title": title,
            "body": body,
        }
        
        if labels:
            data["labels"] = labels
            
        return await self._make_request("POST", f"/repos/{owner}/{repo}/issues", data=data)
    
    async def get_issues(
        self, owner: str, repo: str, state: str = "open", per_page: int = 30
    ) -> List[Dict]:
        """
        Get issues from a repository.
        """
        params = {
            "state": state,
            "per_page": per_page,
        }
        
        return await self._make_request("GET", f"/repos/{owner}/{repo}/issues", params=params)
    
    async def create_comment(
        self, owner: str, repo: str, issue_number: int, body: str
    ) -> Dict:
        """
        Create a comment on an issue.
        """
        data = {
            "body": body,
        }
        
        return await self._make_request(
            "POST", f"/repos/{owner}/{repo}/issues/{issue_number}/comments", data=data
        )


def create_github_client(access_token: str = None) -> GitHubClient:
    """
    Create a GitHub client instance.
    """
    return GitHubClient(access_token=access_token)
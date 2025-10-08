from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List


class IntegrationClient(ABC):
    """
    Abstract base class for all integration clients.
    This ensures all integrations follow the same pattern.
    """
    
    @abstractmethod
    async def _make_request(
        self, method: str, endpoint: str, params: Dict = None, data: Dict = None
    ) -> Dict:
        """
        Make an HTTP request to the integration API.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint
            params: Query parameters
            data: JSON body data
            
        Returns:
            API response as a dictionary
        """
        pass
        
    @abstractmethod
    def get_auth_url(self) -> str:
        """
        Get the OAuth authorization URL for this integration.
        
        Returns:
            Authorization URL string
        """
        pass
        
    @abstractmethod
    async def exchange_code_for_token(self, code: str) -> Dict:
        """
        Exchange an authorization code for an access token.
        
        Args:
            code: Authorization code from the OAuth flow
            
        Returns:
            Token information including access_token and refresh_token
        """
        pass
        
    @abstractmethod
    async def refresh_access_token(self, refresh_token: str) -> Dict:
        """
        Refresh an expired access token.
        
        Args:
            refresh_token: Refresh token from previous authentication
            
        Returns:
            Updated token information
        """
        pass
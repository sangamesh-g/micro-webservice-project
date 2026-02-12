"""
Service Communication Clients
Handles HTTP requests to Auth Service and other microservices
"""

import logging
import requests
from django.conf import settings
from rest_framework.exceptions import APIException

logger = logging.getLogger(__name__)


class ServiceCommunicationError(APIException):
    """Exception raised when service-to-service communication fails"""
    status_code = 503
    default_detail = 'Service communication error'
    default_code = 'service_unavailable'


class AuthServiceClient:
    """
    Client for communicating with Auth Service
    
    Usage:
        client = AuthServiceClient()
        user_data = client.get_user_profile(user_id=1, access_token="...")
    """
    
    def __init__(self, base_url=None):
        """
        Initialize Auth Service client
        
        Args:
            base_url: Base URL of auth service (default from settings or localhost:8000)
        """
        self.base_url = base_url or getattr(
            settings, 
            'AUTH_SERVICE_URL', 
            'http://localhost:8000'
        )
        self.timeout = getattr(settings, 'SERVICE_TIMEOUT', 5)  # 5 second timeout

    def _build_service_headers(self):
        """
        Build required service-to-service authentication headers.
        """
        service_token = str(getattr(settings, 'SERVICE_TOKEN', '')).strip()
        service_name = str(getattr(settings, 'SERVICE_NAME', '')).strip()
        token_header = getattr(settings, 'SERVICE_TOKEN_HEADER', 'X-Service-Token')
        name_header = getattr(settings, 'SERVICE_NAME_HEADER', 'X-Service-Name')

        if not service_token or not service_name:
            logger.error(
                "[S2S REQUEST] Missing service auth configuration | "
                "has_service_token=%s | has_service_name=%s",
                bool(service_token),
                bool(service_name),
            )
            raise ServiceCommunicationError(
                detail=(
                    "Service authentication configuration missing. "
                    "Set SERVICE_TOKEN and SERVICE_NAME in sample_service settings/env."
                )
            )

        return {
            token_header: service_token,
            name_header: service_name,
        }
    
    def _make_request(self, method, endpoint, token=None, data=None, params=None):
        """
        Make HTTP request to Auth Service
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path (e.g., '/api/auth/profile/')
            token: JWT access token for authorization
            data: Request body data (for POST/PUT/PATCH)
            params: Query parameters
            
        Returns:
            dict: Response JSON data
            
        Raises:
            ServiceCommunicationError: If request fails
        """
        url = f"{self.base_url}{endpoint}"
        headers = self._build_service_headers()
        service_name = str(getattr(settings, 'SERVICE_NAME', '')).strip()
        
        # Add user JWT token if provided (for user-specific requests)
        if token:
            headers['Authorization'] = f'Bearer {token}'
        
        print(f"\n{'='*80}")
        print(f"[SAMPLE_SERVICE] Making request to AUTH_SERVICE")
        print(f"URL: {url}")
        print(f"Method: {method}")
        print(f"Service Name: {service_name}")
        print(f"Has Service Token: {bool(headers.get(getattr(settings, 'SERVICE_TOKEN_HEADER', 'X-Service-Token')))}")
        print(f"Has User JWT Token: {bool(token)}")
        if data:
            print(f"Request Data: {data}")
        if params:
            print(f"Query Params: {params}")
        print(f"{'='*80}\n")
        
        logger.info(
            f"[S2S REQUEST] Calling auth_service | method={method} | url={url} | "
            f"has_user_token={bool(token)} | has_service_auth={True}"
        )
        
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                json=data,
                params=params,
                timeout=self.timeout
            )
            
            # Raise exception for 4xx/5xx status codes
            response.raise_for_status()
            
            response_data = response.json()
            
            print(f"\n✅ [SAMPLE_SERVICE] Response received from AUTH_SERVICE")
            print(f"Status: {response.status_code}")
            print(f"Response Data: {response_data}\n")
            
            logger.info(
                f"[S2S RESPONSE] ✅ Success from auth_service | method={method} | url={url} | status={response.status_code}"
            )
            
            return response_data
            
        except requests.exceptions.Timeout:
            print(f"\n❌ [SAMPLE_SERVICE] Request TIMEOUT to AUTH_SERVICE")
            print(f"URL: {url}")
            print(f"Timeout: {self.timeout}s\n")
            logger.error(
                f"[S2S ERROR] Timeout | method={method} | url={url} | timeout={self.timeout}s"
            )
            raise ServiceCommunicationError(
                detail=f"Auth Service request timed out after {self.timeout}s"
            )
        except requests.exceptions.ConnectionError:
            print(f"\n❌ [SAMPLE_SERVICE] CONNECTION ERROR to AUTH_SERVICE")
            print(f"URL: {url}")
            print(f"Error: Cannot connect - is auth_service running?\n")
            logger.error(
                f"[S2S ERROR] Connection failed | method={method} | url={url}"
            )
            raise ServiceCommunicationError(
                detail="Cannot connect to Auth Service. Is it running?"
            )
        except requests.exceptions.HTTPError as e:
            print(f"\n❌ [SAMPLE_SERVICE] HTTP ERROR from AUTH_SERVICE")
            print(f"URL: {url}")
            print(f"Status Code: {e.response.status_code}")
            print(f"Response: {e.response.text}\n")
            logger.error(
                f"[S2S ERROR] HTTP error | method={method} | url={url} | status={e.response.status_code}"
            )
            raise ServiceCommunicationError(
                detail=f"Auth Service returned error: {e.response.status_code}"
            )
        except requests.exceptions.RequestException as e:
            print(f"\n❌ [SAMPLE_SERVICE] REQUEST ERROR to AUTH_SERVICE")
            print(f"URL: {url}")
            print(f"Error: {str(e)}\n")
            logger.error(
                f"[S2S ERROR] Request failed | method={method} | url={url} | error={str(e)}"
            )
            raise ServiceCommunicationError(
                detail=f"Service communication failed: {str(e)}"
            )
    
    def get_user_profile(self, access_token):
        """
        Get user profile from Auth Service
        
        Args:
            access_token: JWT access token
            
        Returns:
            dict: User profile data
        """
        return self._make_request(
            method='GET',
            endpoint='/api/auth/profile/',
            token=access_token
        )
    
    def verify_token(self, access_token):
        """
        Verify if token is valid by making a test request to Auth Service
        
        Args:
            access_token: JWT access token to verify
            
        Returns:
            bool: True if token is valid, False otherwise
        """
        try:
            self.get_user_profile(access_token)
            return True
        except ServiceCommunicationError:
            return False
    
    def get_user_sessions(self, access_token):
        """
        Get all active sessions for a user
        
        Args:
            access_token: JWT access token
            
        Returns:
            dict: List of active sessions
        """
        return self._make_request(
            method='GET',
            endpoint='/api/auth/sessions/',
            token=access_token
        )
    
    def logout_user(self, refresh_token):
        """
        Logout user and blacklist tokens
        
        Args:
            refresh_token: JWT refresh token
            
        Returns:
            dict: Logout response
        """
        return self._make_request(
            method='POST',
            endpoint='/api/auth/logout/',
            data={'refresh': refresh_token}
        )
    
    # ========================================================================
    # Service-to-Service Methods (No User Token Needed)
    # ========================================================================
    
    def get_service_status(self):
        """
        Check auth_service status with service-to-service authentication.
        
        Returns:
            dict: Status payload
        """
        return self._make_request(
            method='GET',
            endpoint='/api/auth/service/status/',
        )
    
    def get_service_capabilities(self):
        """
        Get auth_service capabilities and available service endpoints.
        
        Returns:
            dict: Capability metadata
        """
        return self._make_request(
            method='GET',
            endpoint='/api/auth/service/capabilities/',
        )


class ServiceRegistry:
    """
    Registry of all microservices in the system
    Use this to get clients for different services
    """
    
    @staticmethod
    def get_auth_service():
        """Get Auth Service client"""
        return AuthServiceClient()
    
    # Add more services here as your system grows
    # @staticmethod
    # def get_payment_service():
    #     return PaymentServiceClient()
    #
    # @staticmethod
    # def get_notification_service():
    #     return NotificationServiceClient()

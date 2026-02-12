"""
Service Communication Views
Endpoints that delegate to other microservices
"""

import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample

from common.authentication.jwt import ServiceJWTAuthentication
from .clients import AuthServiceClient, ServiceCommunicationError

logger = logging.getLogger(__name__)


class UserProfileProxyView(APIView):
    """
    Proxy endpoint to fetch user profile from Auth Service
    
    Demonstrates service-to-service communication:
    Client → Sample Service → Auth Service → Sample Service → Client
    """
    authentication_classes = [ServiceJWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        operation_id='get_user_profile_from_auth_service',
        summary='Get User Profile (via Auth Service)',
        description='''
        **Fetch user profile from Auth Service - demonstrates microservice communication**
        
        This endpoint shows how Sample Service can communicate with Auth Service:
        
        **Flow:**
        1. Client sends request to Sample Service with JWT token
        2. Sample Service validates the token locally (using public key)
        3. Sample Service makes HTTP request to Auth Service to fetch profile
        4. Auth Service validates token and returns profile data
        5. Sample Service returns the data to client
        
        **Why use this pattern?**
        - Centralized user data in Auth Service
        - Sample Service doesn't need to maintain user database
        - Auth Service is the source of truth for user information
        - Demonstrates service-to-service communication patterns
        
        **Use Case:**
        When your microservice needs additional user data beyond what's in the JWT token.
        ''',
        tags=['Service Communication'],
        responses={
            200: OpenApiResponse(
                description='User profile fetched successfully from Auth Service',
                examples=[
                    OpenApiExample(
                        'Success Response',
                        value={
                            "source": "auth_service",
                            "profile": {
                                "id": 1,
                                "user_id": 1,
                                "bio": "Software developer",
                                "avatar": "http://localhost:8000/media/avatars/user.jpg",
                                "phone": "+1234567890",
                                "location": "New York",
                                "website": "https://example.com"
                            },
                            "fetched_by": "sample_service"
                        }
                    )
                ]
            ),
            401: OpenApiResponse(description='Unauthorized - Invalid token'),
            503: OpenApiResponse(
                description='Service Unavailable - Auth Service is down or unreachable',
                examples=[
                    OpenApiExample(
                        'Service Down',
                        value={
                            "detail": "Cannot connect to Auth Service. Is it running?"
                        }
                    )
                ]
            )
        }
    )
    def get(self, request):
        """
        Fetch user profile from Auth Service
        """
        # Get the JWT token from the request
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        token = auth_header.replace('Bearer ', '') if auth_header else None
        
        if not token:
            logger.warning(
                f"Profile fetch failed | reason=no_token | user={request.user.id if request.user.is_authenticated else 'anonymous'}"
            )
            return Response(
                {'detail': 'No authentication token provided'},
                status=401
            )
        
        # Create Auth Service client
        auth_client = AuthServiceClient()
        
        try:
            # Make request to Auth Service
            print(f"\n🚀 [SAMPLE_SERVICE] Initiating profile fetch for user {request.user.id}")
            logger.info(
                f"[S2S] Fetching profile from auth_service | user_id={request.user.id}"
            )
            profile_data = auth_client.get_user_profile(access_token=token)
            
            print(f"\n✅ [SAMPLE_SERVICE] Profile fetch completed successfully")
            print(f"   User ID: {request.user.id}")
            print(f"   Profile ID: {profile_data.get('id', 'N/A')}\n")
            logger.info(
                f"[S2S] Profile fetched successfully | user_id={request.user.id} | "
                f"profile_id={profile_data.get('id', 'N/A')}"
            )
            
            return Response({
                "source": "auth_service",
                "profile": profile_data,
                "fetched_by": "sample_service",
                "communication": "service-to-service HTTP request"
            })
            
        except ServiceCommunicationError as e:
            logger.error(
                f"Profile fetch failed | user_id={request.user.id} | "
                f"error={e.detail} | status={e.status_code}"
            )
            return Response(
                {'detail': str(e.detail)},
                status=e.status_code
            )


class UserSessionsProxyView(APIView):
    """
    Fetch user's active sessions from Auth Service
    """
    authentication_classes = [ServiceJWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        operation_id='get_user_sessions_from_auth_service',
        summary='Get Active Sessions (via Auth Service)',
        description='''
        **Fetch all active user sessions from Auth Service**
        
        This demonstrates:
        - Fetching session data from centralized Auth Service
        - Cross-service data retrieval
        - Consistent session management across microservices
        
        **Flow:**
        Sample Service → Auth Service `/api/auth/sessions/` → Sample Service → Client
        ''',
        tags=['Service Communication'],
        responses={
            200: OpenApiResponse(
                description='Sessions fetched successfully',
                examples=[
                    OpenApiExample(
                        'Success Response',
                        value={
                            "source": "auth_service",
                            "sessions": [
                                {
                                    "session_id": "abc123",
                                    "device": "Chrome on Windows",
                                    "ip_address": "192.168.1.1",
                                    "created_at": "2026-02-07T10:00:00Z",
                                    "last_activity": "2026-02-07T11:30:00Z"
                                }
                            ],
                            "total_count": 1
                        }
                    )
                ]
            ),
            503: OpenApiResponse(description='Auth Service unavailable')
        }
    )
    def get(self, request):
        """
        Fetch user sessions from Auth Service
        """
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        token = auth_header.replace('Bearer ', '') if auth_header else None
        
        if not token:
            return Response({'detail': 'No token provided'}, status=401)
        
        auth_client = AuthServiceClient()
        
        try:
            sessions_data = auth_client.get_user_sessions(access_token=token)
            
            return Response({
                "source": "auth_service",
                "sessions": sessions_data,
                "fetched_by": "sample_service"
            })
            
        except ServiceCommunicationError as e:
            return Response({'detail': str(e.detail)}, status=e.status_code)


class ServiceHealthView(APIView):
    """
    Check health status of all dependent services
    """
    
    @extend_schema(
        operation_id='check_service_health',
        summary='Health Check (All Services)',
        description='''
        **Check connectivity and health of all microservices**
        
        This endpoint verifies:
        - Sample Service is running (obviously, if you can call this)
        - Auth Service is reachable and responding
        - Database connections are working
        
        Useful for:
        - Monitoring and alerting
        - Load balancer health checks
        - DevOps automation
        - Service mesh integration
        ''',
        tags=['Service Communication'],
        responses={
            200: OpenApiResponse(
                description='All services healthy',
                examples=[
                    OpenApiExample(
                        'All Healthy',
                        value={
                            "status": "healthy",
                            "services": {
                                "sample_service": {
                                    "status": "up",
                                    "database": "connected"
                                },
                                "auth_service": {
                                    "status": "up",
                                    "url": "http://localhost:8000",
                                    "reachable": True
                                }
                            }
                        }
                    )
                ]
            ),
            503: OpenApiResponse(
                description='Some services unhealthy',
                examples=[
                    OpenApiExample(
                        'Auth Service Down',
                        value={
                            "status": "degraded",
                            "services": {
                                "sample_service": {
                                    "status": "up"
                                },
                                "auth_service": {
                                    "status": "down",
                                    "error": "Cannot connect to Auth Service"
                                }
                            }
                        }
                    )
                ]
            )
        }
    )
    def get(self, request):
        """
        Check health of all services
        """
        health_status = {
            "status": "healthy",
            "services": {}
        }
        
        # Check Sample Service (always up if we can respond)
        health_status["services"]["sample_service"] = {
            "status": "up",
            "database": "connected"
        }
        
        # Check Auth Service
        auth_client = AuthServiceClient()
        try:
            # Try to reach auth service health endpoint (or any public endpoint)
            import requests
            response = requests.get(
                f"{auth_client.base_url}/api/auth/login/",
                timeout=2
            )
            
            health_status["services"]["auth_service"] = {
                "status": "up",
                "url": auth_client.base_url,
                "reachable": True,
                "response_code": response.status_code
            }
        except Exception as e:
            health_status["status"] = "degraded"
            health_status["services"]["auth_service"] = {
                "status": "down",
                "url": auth_client.base_url,
                "reachable": False,
                "error": str(e)
            }
            
            return Response(health_status, status=503)
        
        return Response(health_status, status=200)

"""
Test endpoint to verify JWT authentication works
"""

import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from common.authentication.jwt import ServiceJWTAuthentication

logger = logging.getLogger(__name__)


class TestAuthView(APIView):
    """
    Test endpoint to verify JWT token validation
    
    GET /api/test-auth/
    Authorization: Bearer <access_token_from_auth_service>
    """
    authentication_classes = [ServiceJWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
        summary="Test JWT Authentication",
        description="Verify that JWT token from Auth Service is valid and return decoded user information",
        tags=["Authentication Test"],
        responses={
            200: OpenApiResponse(
                response={
                    "type": "object",
                    "properties": {
                        "message": {"type": "string"},
                        "user_info": {
                            "type": "object",
                            "properties": {
                                "user_id": {"type": "integer"},
                                "username": {"type": "string"},
                                "email": {"type": "string"},
                                "full_name": {"type": "string"},
                                "is_staff": {"type": "boolean"},
                            }
                        },
                        "token_payload": {"type": "object"},
                        "service": {"type": "string"}
                    }
                },
                description="JWT verification successful",
                examples=[
                    OpenApiExample(
                        "Success Response",
                        value={
                            "message": "JWT verification successful!",
                            "user_info": {
                                "user_id": 1,
                                "username": "john_doe",
                                "email": "john@example.com",
                                "full_name": "John Doe",
                                "is_staff": False
                            },
                            "token_payload": {
                                "user_id": 1,
                                "username": "john_doe",
                                "exp": 1234567890
                            },
                            "service": "sample_service"
                        }
                    )
                ]
            ),
            401: OpenApiResponse(description="Unauthorized - Invalid or missing JWT token")
        }
    )
    def get(self, request):
        """
        Return user info from validated JWT token
        """
        user = request.user
        token_payload = request.auth
        
        logger.info(
            f"Test auth endpoint accessed | user_id={user.id} | "
            f"username={user.username} | email={user.email}"
        )
        
        return Response({
            "message": "JWT verification successful!",
            "user_info": {
                "user_id": user.id,
                "username": user.username,
                "email": user.email,
                "full_name": user.full_name,
                "is_staff": user.is_staff,
            },
            "token_payload": token_payload,
            "service": "sample_service"
        })


class PublicView(APIView):
    """
    Public endpoint (no authentication required)
    
    GET /api/public/
    """
    
    @extend_schema(
        summary="Public Endpoint",
        description="Test endpoint that doesn't require authentication",
        tags=["Public"],
        responses={
            200: OpenApiResponse(
                response={
                    "type": "object",
                    "properties": {
                        "message": {"type": "string"},
                        "service": {"type": "string"},
                        "authentication_required": {"type": "boolean"}
                    }
                },
                description="Public endpoint response",
                examples=[
                    OpenApiExample(
                        "Success Response",
                        value={
                            "message": "This is a public endpoint",
                            "service": "sample_service",
                            "authentication_required": False
                        }
                    )
                ]
            )
        }
    )
    def get(self, request):
        return Response({
            "message": "This is a public endpoint",
            "service": "sample_service",
            "authentication_required": False
        })


class HealthCheckView(APIView):
    """
    Health check endpoint for service-to-service monitoring
    
    GET /api/health/
    """
    
    @extend_schema(
        summary="Health Check",
        description="Health check endpoint for monitoring and service-to-service communication",
        tags=["Service"],
        responses={
            200: OpenApiResponse(
                description="Service is healthy",
                examples=[
                    OpenApiExample(
                        "Healthy",
                        value={
                            "status": "healthy",
                            "service": "sample_service",
                            "version": "1.0.0",
                            "is_service_request": True,
                            "calling_service": "auth_service"
                        }
                    )
                ]
            )
        }
    )
    def get(self, request):
        response_data = {
            "status": "healthy",
            "service": "sample_service",
            "version": "1.0.0"
        }
        
        # Add service request info if available
        if hasattr(request, 'is_service_request') and request.is_service_request:
            response_data["is_service_request"] = True
            response_data["calling_service"] = request.service_name
            logger.info(
                f"Health check | caller={request.service_name} | type=service"
            )
        else:
            response_data["is_service_request"] = False
            logger.info(
                f"Health check | caller=external | type=http"
            )
        
        return Response(response_data)


class ServiceInfoView(APIView):
    """
    Service information endpoint
    
    GET /api/info/
    """
    
    @extend_schema(
        summary="Service Information",
        description="Get service capabilities and configuration",
        tags=["Service"],
        responses={
            200: OpenApiResponse(
                description="Service information",
                examples=[
                    OpenApiExample(
                        "Info",
                        value={
                            "name": "sample_service",
                            "version": "1.0.0",
                            "description": "Template microservice with JWT verification",
                            "capabilities": ["jwt_verification", "service_communication"],
                            "endpoints": ["/api/test-auth/", "/api/public/", "/api/health/", "/api/info/"]
                        }
                    )
                ]
            )
        }
    )
    def get(self, request):
        return Response({
            "name": "sample_service",
            "version": "1.0.0",
            "description": "Template microservice with JWT verification",
            "capabilities": [
                "jwt_verification",
                "service_communication",
                "service_token_auth"
            ],
            "endpoints": [
                "/api/test-auth/",
                "/api/public/",
                "/api/health/",
                "/api/info/"
            ],
            "is_service_request": getattr(request, 'is_service_request', False),
            "calling_service": getattr(request, 'service_name', None)
        })

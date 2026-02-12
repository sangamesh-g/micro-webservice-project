"""
Service health and information endpoints
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample


class HealthCheckView(APIView):
    """
    Health check endpoint for service-to-service monitoring
    
    GET /api/auth/health/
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
                            "service": "auth_service",
                            "version": "1.0.0",
                            "is_service_request": True,
                            "calling_service": "sample_service"
                        }
                    )
                ]
            )
        }
    )
    def get(self, request):
        response_data = {
            "status": "healthy",
            "service": "auth_service",
            "version": "1.0.0"
        }
        
        # Add service request info if available
        if hasattr(request, 'is_service_request') and request.is_service_request:
            response_data["is_service_request"] = True
            response_data["calling_service"] = request.service_name
        else:
            response_data["is_service_request"] = False
        
        return Response(response_data)


class ServiceInfoView(APIView):
    """
    Service information endpoint
    
    GET /api/auth/info/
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
                            "name": "auth_service",
                            "version": "1.0.0",
                            "description": "Authentication and authorization service with RBAC",
                            "capabilities": ["jwt_signing", "user_auth", "session_management"],
                            "endpoints": ["/api/auth/login/", "/api/auth/register/", "/api/auth/profile/"]
                        }
                    )
                ]
            )
        }
    )
    def get(self, request):
        return Response({
            "name": "auth_service",
            "version": "1.0.0",
            "description": "Authentication and authorization service with RBAC",
            "capabilities": [
                "jwt_signing",
                "user_authentication",
                "session_management",
                "service_token_auth"
            ],
            "endpoints": [
                "/api/auth/login/",
                "/api/auth/register/",
                "/api/auth/refresh/",
                "/api/auth/logout/",
                "/api/auth/profile/",
                "/api/auth/sessions/",
                "/api/auth/health/",
                "/api/auth/info/"
            ],
            "is_service_request": getattr(request, 'is_service_request', False),
            "calling_service": getattr(request, 'service_name', None)
        })

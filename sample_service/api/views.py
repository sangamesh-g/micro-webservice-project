"""
Test endpoint to verify JWT authentication works
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from common.authentication.jwt import ServiceJWTAuthentication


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

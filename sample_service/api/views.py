"""
Test endpoint to verify JWT authentication works
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from common.authentication.jwt import ServiceJWTAuthentication


class TestAuthView(APIView):
    """
    Test endpoint to verify JWT token validation
    
    GET /api/test-auth/
    Authorization: Bearer <access_token_from_auth_service>
    """
    authentication_classes = [ServiceJWTAuthentication]
    permission_classes = [IsAuthenticated]
    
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
    
    def get(self, request):
        return Response({
            "message": "This is a public endpoint",
            "service": "sample_service",
            "authentication_required": False
        })

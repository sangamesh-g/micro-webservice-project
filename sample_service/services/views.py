"""
Service Communication Views
Endpoints that delegate to other microservices
"""

import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from drf_spectacular.utils import extend_schema, OpenApiExample

from common.authentication.jwt import ServiceJWTAuthentication
from .clients import AuthServiceClient

logger = logging.getLogger(__name__)


def _get_bearer_token(request):
    header = request.META.get("HTTP_AUTHORIZATION", "")
    parts = header.split()
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1]
    return None


class AuthUserProfileProxyView(APIView):
    """Fetch current user profile by proxying request to auth_service."""

    authentication_classes = [ServiceJWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        operation_id="auth_user_profile_proxy",
        summary="Get user profile from auth service",
        tags=["Service Requests"],
        responses={200: {"type": "object"}, 401: {"type": "object"}, 503: {"type": "object"}},
    )
    def get(self, request):
        client = AuthServiceClient()
        access_token = _get_bearer_token(request)
        data = client.get_user_profile(access_token=access_token)

        logger.info("Profile proxy success | user_id=%s", request.user.id)
        return Response(
            {
                "success": True,
                "message": "Profile fetched from auth service",
                "data": data,
            }
        )


class AuthUserSessionsProxyView(APIView):
    """Fetch active sessions from auth_service and include a quick summary."""

    authentication_classes = [ServiceJWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        operation_id="auth_user_sessions_proxy",
        summary="Get user sessions from auth service",
        tags=["Service Requests"],
        responses={200: {"type": "object"}, 401: {"type": "object"}, 503: {"type": "object"}},
    )
    def get(self, request):
        client = AuthServiceClient()
        access_token = _get_bearer_token(request)
        data = client.get_user_sessions(access_token=access_token)

        sessions = data.get("data", {}).get("sessions", []) if isinstance(data, dict) else []
        logger.info("Session proxy success | user_id=%s | count=%s", request.user.id, len(sessions))
        return Response(
            {
                "success": True,
                "message": "Sessions fetched from auth service",
                "data": data,
                "summary": {"active_sessions_count": len(sessions)},
            }
        )


class AuthServiceStatusProxyView(APIView):
    """Check auth service connectivity using service-to-service authentication."""

    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="auth_service_status_proxy",
        summary="Check auth service status",
        tags=["Service Requests"],
        responses={200: {"type": "object"}, 503: {"type": "object"}},
        examples=[
            OpenApiExample(
                "Status response",
                value={"success": True, "message": "Auth service is reachable"},
                response_only=True,
            )
        ],
    )
    def get(self, request):
        client = AuthServiceClient()
        data = client.get_service_status()
        logger.info("Auth service status check succeeded")
        return Response(
            {
                "success": True,
                "message": "Auth service is reachable",
                "data": data,
            }
        )


class AuthUserLogoutProxyView(APIView):
    """Logout user in auth_service by forwarding refresh token."""

    authentication_classes = [ServiceJWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        operation_id="auth_user_logout_proxy",
        summary="Logout user through auth service",
        description="Proxies refresh-token logout request to auth_service.",
        tags=["Service Requests"],
        request={"type": "object"},
        responses={200: {"type": "object"}, 400: {"type": "object"}, 503: {"type": "object"}},
    )
    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response(
                {
                    "success": False,
                    "message": "refresh token is required",
                    "errors": {"refresh": ["This field is required."]},
                },
                status=400,
            )

        client = AuthServiceClient()
        data = client.logout_user(refresh_token=refresh_token)
        logger.info("Logout proxy success | user_id=%s", request.user.id)
        return Response(
            {
                "success": True,
                "message": "Logout processed by auth service",
                "data": data,
            }
        )

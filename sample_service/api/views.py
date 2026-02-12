"""
User-facing API views for sample_service.
"""

import logging
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from drf_spectacular.utils import extend_schema, OpenApiExample

from common.authentication.jwt import ServiceJWTAuthentication

logger = logging.getLogger(__name__)


class PublicWelcomeView(APIView):
    """Public endpoint that helps verify the service is reachable."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        operation_id="public_welcome",
        summary="Public welcome endpoint",
        description="Returns a simple payload for connectivity checks without authentication.",
        tags=["Public"],
        responses={200: {"type": "object"}},
        examples=[
            OpenApiExample(
                "Welcome response",
                value={
                    "success": True,
                    "message": "Sample Service is reachable",
                    "service": "sample_service",
                },
                response_only=True,
            )
        ],
    )
    def get(self, request):
        return Response(
            {
                "success": True,
                "message": "Sample Service is reachable",
                "service": "sample_service",
            }
        )


class CurrentUserContextView(APIView):
    """Returns authenticated user identity and token claim context."""

    authentication_classes = [ServiceJWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        operation_id="current_user_context",
        summary="Get current user context",
        description="Useful example of an authenticated endpoint that returns user and request context.",
        tags=["Users"],
        responses={200: {"type": "object"}, 401: {"type": "object"}},
    )
    def get(self, request):
        auth_claims = request.auth if isinstance(request.auth, dict) else {}
        logger.info("User context fetched | user_id=%s", request.user.id)
        return Response(
            {
                "success": True,
                "message": "User context fetched successfully",
                "data": {
                    "user": {
                        "id": str(request.user.id),
                        "email": request.user.email,
                        "username": request.user.username,
                        "full_name": request.user.full_name,
                        "is_staff": bool(request.user.is_staff),
                    },
                    "token_claims": {
                        "token_type": auth_claims.get("token_type"),
                        "jti": auth_claims.get("jti"),
                        "iat": auth_claims.get("iat"),
                        "exp": auth_claims.get("exp"),
                    },
                },
            }
        )


class UserTaskPreviewView(APIView):
    """Example endpoint that processes a user request payload."""

    authentication_classes = [ServiceJWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        operation_id="user_task_preview",
        summary="Preview a user task request",
        description="Accepts a request body and returns a structured preview response.",
        tags=["Users"],
        request={"type": "object"},
        responses={200: {"type": "object"}, 400: {"type": "object"}},
        examples=[
            OpenApiExample(
                "Task preview request",
                value={"task_name": "monthly_report", "priority": "high"},
                request_only=True,
            )
        ],
    )
    def post(self, request):
        task_name = str(request.data.get("task_name", "")).strip()
        priority = str(request.data.get("priority", "normal")).strip().lower()

        if not task_name:
            return Response(
                {
                    "success": False,
                    "message": "task_name is required",
                    "errors": {"task_name": ["This field is required."]},
                },
                status=400,
            )

        if priority not in {"low", "normal", "high"}:
            return Response(
                {
                    "success": False,
                    "message": "priority must be one of: low, normal, high",
                },
                status=400,
            )

        eta_minutes = {"low": 60, "normal": 30, "high": 10}[priority]
        scheduled_at = timezone.now().isoformat()

        logger.info(
            "Task preview created | user_id=%s | task_name=%s | priority=%s",
            request.user.id,
            task_name,
            priority,
        )
        return Response(
            {
                "success": True,
                "message": "Task preview created",
                "data": {
                    "task_name": task_name,
                    "priority": priority,
                    "scheduled_at": scheduled_at,
                    "estimated_processing_minutes": eta_minutes,
                },
            }
        )


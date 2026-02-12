import logging

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiParameter

from common.responses import APIResponse
from common.exceptions import ValidationFailedException, UserNotFound
from ..models.user import User
from ..models.session import UserSession

logger = logging.getLogger("apps.users.views")


class ServiceStatusView(APIView):
    """Service-to-service status endpoint for upstream services."""

    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="service_status",
        summary="Auth service status for trusted services",
        tags=["Service Integration"],
        responses={200: {"type": "object"}, 403: {"type": "object"}},
    )
    def get(self, request):
        self._ensure_service_request(request)
        return APIResponse.success(
            message="Auth service is available",
            data={
                "service": "auth_service",
                "authenticated_service": request.service_name,
                "status": "available",
            },
        )

    def _ensure_service_request(self, request):
        if not getattr(request, "is_service_request", False):
            raise ValidationFailedException(
                detail="This endpoint is only available for authenticated service-to-service requests."
            )


class ServiceCapabilitiesView(APIView):
    """Lists service-oriented capabilities exposed by auth_service."""

    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="service_capabilities",
        summary="Auth service capabilities for trusted services",
        tags=["Service Integration"],
        responses={200: {"type": "object"}, 403: {"type": "object"}},
    )
    def get(self, request):
        self._ensure_service_request(request)
        return APIResponse.success(
            message="Service capabilities fetched",
            data={
                "service": "auth_service",
                "authenticated_service": request.service_name,
                "capabilities": [
                    "jwt_validation",
                    "profile_lookup",
                    "session_lookup",
                    "token_refresh",
                    "logout",
                ],
                "service_endpoints": {
                    "status": "/api/auth/service/status/",
                    "capabilities": "/api/auth/service/capabilities/",
                    "user_summary": "/api/auth/service/users/{user_id}/summary/",
                },
            },
        )

    def _ensure_service_request(self, request):
        if not getattr(request, "is_service_request", False):
            raise ValidationFailedException(
                detail="This endpoint is only available for authenticated service-to-service requests."
            )


class ServiceUserSummaryView(APIView):
    """Returns user summary data useful for other internal services."""

    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        operation_id="service_user_summary",
        summary="Get user summary for service integrations",
        tags=["Service Integration"],
        parameters=[
            OpenApiParameter(
                name="user_id",
                type=str,
                location=OpenApiParameter.PATH,
                description="User UUID",
            )
        ],
        responses={200: {"type": "object"}, 404: {"type": "object"}},
    )
    def get(self, request, user_id):
        self._ensure_service_request(request)
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            raise UserNotFound(detail="Requested user does not exist")

        active_sessions = UserSession.objects.filter(user=user, is_active=True).count()
        profile = getattr(user, "profile", None)

        logger.info(
            "Service user summary returned | requested_by=%s | user_id=%s",
            request.service_name,
            user.id,
        )
        return APIResponse.success(
            message="User summary fetched",
            data={
                "user": {
                    "id": str(user.id),
                    "email": user.email,
                    "username": user.username,
                    "full_name": user.full_name,
                    "is_active": bool(user.is_active),
                    "is_staff": bool(user.is_staff),
                    "created_at": user.created_at,
                },
                "profile": {
                    "has_profile": bool(profile),
                    "timezone": profile.timezone if profile else None,
                    "language": profile.language if profile else None,
                    "profile_visibility": profile.profile_visibility if profile else None,
                },
                "sessions": {"active_count": active_sessions},
                "requested_by_service": request.service_name,
            },
            status_code=status.HTTP_200_OK,
        )

    def _ensure_service_request(self, request):
        if not getattr(request, "is_service_request", False):
            raise ValidationFailedException(
                detail="This endpoint is only available for authenticated service-to-service requests."
            )

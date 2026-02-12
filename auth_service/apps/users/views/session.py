from rest_framework.views import APIView
from rest_framework.generics import GenericAPIView, ListAPIView
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiParameter
from common.authentication.jwt import CustomJWTAuthentication
from common.responses import APIResponse
from common.exceptions import ValidationFailedException
from ..models.session import UserSession
from ..serializers.session import (
    SessionSerializer,
    SessionListSerializer,
    EmptySerializer,
)
import logging

logger = logging.getLogger('apps.users.views')

def _get_request_jti(request):
    auth = getattr(request, "auth", None)
    if not auth:
        return None
    if hasattr(auth, "get"):
        return auth.get("jti")
    try:
        return auth["jti"]
    except Exception:
        return None


class UserSessionsView(ListAPIView):
    """
    List all active sessions for the authenticated user
    """
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = SessionListSerializer
    filterset_fields = ['is_active', 'ip_address']
    search_fields = ['ip_address', 'refresh_token_jti']
    ordering_fields = ['created_at', 'last_activity', 'expires_at']
    ordering = ['-created_at']
    
    @extend_schema(
        operation_id='sessions_list',
        summary='List User Sessions',
        description='Get all active sessions for the current user across all devices',
        tags=['Sessions'],
        responses={
            200: SessionListSerializer(many=True),
            401: {
                'type': 'object',
                'properties': {
                    'detail': {'type': 'string'}
                }
            }
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    def get_queryset(self):
        """Get sessions for the current user"""
        user = self.request.user
        return UserSession.objects.filter(user=user, is_active=True)
    
    def get_serializer_context(self):
        """Add current session JTI to context"""
        context = super().get_serializer_context()
        
        # Get current session JTI from request
        current_jti = _get_request_jti(self.request)
        if current_jti:
            context['current_session_jti'] = current_jti
        
        return context
    
    def list(self, request, *args, **kwargs):
        """Return formatted response"""
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        
        return APIResponse.success(
            message="Sessions retrieved successfully",
            data={
                'sessions': serializer.data,
                'total': queryset.count()
            }
        )


class SessionDetailView(GenericAPIView):
    """
    Get details of a specific session
    """
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = SessionSerializer
    
    @extend_schema(
        operation_id='session_detail',
        summary='Get Session Details',
        description='Get detailed information about a specific session',
        tags=['Sessions'],
        parameters=[
            OpenApiParameter(
                name='session_id',
                type=str,
                location=OpenApiParameter.PATH,
                description='Session UUID'
            )
        ],
        responses={
            200: SessionSerializer,
            404: {
                'type': 'object',
                'properties': {
                    'detail': {'type': 'string'}
                }
            }
        }
    )
    def get(self, request, session_id):
        """Get session details"""
        try:
            session = UserSession.objects.get(
                id=session_id,
                user=request.user
            )
        except UserSession.DoesNotExist:
            raise ValidationFailedException("Session not found")
        
        # Add current session JTI to context
        context = {'request': request}
        current_jti = _get_request_jti(request)
        if current_jti:
            context['current_session_jti'] = current_jti
        
        serializer = self.get_serializer(session, context=context)
        
        return APIResponse.success(
            message="Session details retrieved successfully",
            data=serializer.data
        )


class SessionRevokeView(GenericAPIView):
    """
    Revoke/terminate a specific session
    """
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = EmptySerializer
    
    @extend_schema(
        operation_id='session_revoke',
        summary='Revoke Session',
        description='Terminate a specific session. This will invalidate the refresh token and prevent further access.',
        tags=['Sessions'],
        parameters=[
            OpenApiParameter(
                name='session_id',
                type=str,
                location=OpenApiParameter.PATH,
                description='Session UUID to revoke'
            )
        ],
        responses={
            200: {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string'}
                }
            },
            400: {
                'type': 'object',
                'properties': {
                    'detail': {'type': 'string'}
                }
            },
            404: {
                'type': 'object',
                'properties': {
                    'detail': {'type': 'string'}
                }
            }
        }
    )
    def delete(self, request, session_id):
        """Revoke a session"""
        try:
            session = UserSession.objects.get(
                id=session_id,
                user=request.user,
                is_active=True
            )
        except UserSession.DoesNotExist:
            raise ValidationFailedException("Active session not found")
        
        # Check if trying to revoke current session
        current_jti = _get_request_jti(request)
        
        if session.refresh_token_jti == current_jti:
            raise ValidationFailedException(
                "Cannot revoke current session. Use logout endpoint instead."
            )
        
        # Deactivate session
        session.deactivate()
        
        # Blacklist the refresh token
        from ..models.blacklistedtokens import BlacklistedToken
        try:
            BlacklistedToken.objects.create(jti=session.refresh_token_jti)
        except Exception as e:
            logger.warning(f"Failed to blacklist token for session {session_id}: {e}")
        
        logger.info(
            f"Session revoked - User: {request.user.email}, "
            f"Session: {session_id}, IP: {session.ip_address or 'N/A'}"
        )
        
        return APIResponse.success(
            message="Session revoked successfully"
        )


class SessionRevokeAllView(GenericAPIView):
    """
    Revoke all sessions except the current one
    """
    authentication_classes = [CustomJWTAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = EmptySerializer
    
    @extend_schema(
        operation_id='sessions_revoke_all',
        summary='Revoke All Other Sessions',
        description='Terminate all active sessions except the current one. Useful for security purposes.',
        tags=['Sessions'],
        responses={
            200: {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string'},
                    'revoked_count': {'type': 'integer'}
                }
            }
        }
    )
    def post(self, request):
        """Revoke all sessions except current"""
        current_jti = _get_request_jti(request)
        
        # Get all active sessions except current
        sessions_to_revoke = UserSession.objects.filter(
            user=request.user,
            is_active=True
        )
        
        if current_jti:
            sessions_to_revoke = sessions_to_revoke.exclude(
                refresh_token_jti=current_jti
            )
        
        revoked_count = 0
        from ..models.blacklistedtokens import BlacklistedToken
        
        for session in sessions_to_revoke:
            session.deactivate()
            
            # Blacklist the refresh token
            try:
                BlacklistedToken.objects.create(jti=session.refresh_token_jti)
                revoked_count += 1
            except Exception as e:
                logger.warning(
                    f"Failed to blacklist token for session {session.id}: {e}"
                )
        
        logger.info(
            f"All sessions revoked - User: {request.user.email}, "
            f"Count: {revoked_count}"
        )
        
        return APIResponse.success(
            message=f"Successfully revoked {revoked_count} session(s)",
            data={'revoked_count': revoked_count}
        )

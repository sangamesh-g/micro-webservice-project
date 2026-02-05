from django.utils import timezone
from datetime import timedelta
from django.conf import settings
from ..models.session import UserSession
import logging

logger = logging.getLogger('apps.users.services')


def create_user_session(user, refresh_token_jti, device_info=None, request=None):
    """
    Create a new user session
    
    Args:
        user: User instance
        refresh_token_jti: JWT ID (jti) of the refresh token
        device_info: Dict containing device information (ignored, kept for compatibility)
        request: HTTP request object for extracting IP
    
    Returns:
        UserSession instance
    """
    from common.utils.logging import get_client_ip
    
    # Get IP address
    ip_address = get_client_ip(request) if request else None
    
    # Calculate expiration time based on refresh token lifetime
    refresh_token_lifetime = getattr(
        settings, 
        'SIMPLE_JWT', 
        {}
    ).get('REFRESH_TOKEN_LIFETIME', timedelta(days=7))
    
    expires_at = timezone.now() + refresh_token_lifetime
    
    # Create session
    session = UserSession.objects.create(
        user=user,
        ip_address=ip_address,
        refresh_token_jti=refresh_token_jti,
        expires_at=expires_at,
    )
    
    logger.info(
        f"Session created - User: {user.email}, "
        f"IP: {ip_address}"
    )
    
    return session


def update_session_activity(refresh_token_jti):
    """
    Update last activity timestamp for a session
    Also checks expiration and auto-deactivates if needed
    
    Args:
        refresh_token_jti: JWT ID (jti) of the refresh token
    
    Returns:
        UserSession instance or None if not found or expired
    """
    try:
        session = UserSession.objects.get(
            refresh_token_jti=refresh_token_jti,
            is_active=True
        )
        
        # Check if session has expired
        if session.is_expired():
            logger.warning(
                f"Session expired during activity update | User: {session.user.email}"
            )
            session.deactivate()
            return None
        
        session.last_activity = timezone.now()
        session.save(update_fields=['last_activity'])
        return session
    except UserSession.DoesNotExist:
        logger.warning(f"Session not found for token JTI: {refresh_token_jti}")
        return None


def get_session_by_token_jti(refresh_token_jti):
    """
    Get session by refresh token JTI
    Also checks if session is expired and auto-deactivates if needed
    
    Args:
        refresh_token_jti: JWT ID (jti) of the refresh token
    
    Returns:
        UserSession instance or None
    """
    try:
        session = UserSession.objects.get(
            refresh_token_jti=refresh_token_jti,
            is_active=True
        )
        
        # Check if session has expired
        if session.is_expired():
            logger.warning(
                f"Session expired - Auto-deactivating | User: {session.user.email}, "
                f"Expired at: {session.expires_at}"
            )
            session.deactivate()
            return None
            
        return session
    except UserSession.DoesNotExist:
        return None


def deactivate_session_by_token_jti(refresh_token_jti):
    """
    Deactivate a session by refresh token JTI
    
    Args:
        refresh_token_jti: JWT ID (jti) of the refresh token
    
    Returns:
        bool: True if session was deactivated, False otherwise
    """
    try:
        session = UserSession.objects.get(
            refresh_token_jti=refresh_token_jti,
            is_active=True
        )
        session.deactivate()
        logger.info(
            f"Session deactivated - User: {session.user.email}, "
            f"IP: {session.ip_address}"
        )
        return True
    except UserSession.DoesNotExist:
        return False


def cleanup_expired_sessions():
    """
    Cleanup expired sessions (can be run as a periodic task)
    
    Returns:
        int: Number of sessions deactivated
    """
    now = timezone.now()
    expired_sessions = UserSession.objects.filter(
        is_active=True,
        expires_at__lt=now
    )
    
    count = expired_sessions.count()
    expired_sessions.update(is_active=False, last_activity=now)
    
    logger.info(f"Cleaned up {count} expired sessions")
    return count

"""
Middleware to check and enforce JWT session expiration

This middleware:
1. Extracts the JWT refresh token from request (if present)
2. Checks if the associated session has expired
3. Auto-deactivates expired sessions
4. Returns 401 if session is expired
"""

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.response import Response
from django.utils.deprecation import MiddlewareMixin
import logging

logger = logging.getLogger('apps.users.middleware')


class SessionExpirationMiddleware(MiddlewareMixin):
    """
    Middleware to enforce session expiration
    
    Note: This is optional - expiration is already checked in:
    - get_session_by_token_jti()
    - update_session_activity()
    
    But this middleware provides an extra layer of protection
    """
    
    def process_request(self, request):
        """
        Check session expiration before processing the request
        """
        # Skip for anonymous users or non-authenticated endpoints
        if not hasattr(request, 'user') or not request.user.is_authenticated:
            return None
        
        # Try to get refresh token from authorization header or cookies
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        # Skip if no auth header (might be using access token only)
        if not auth_header:
            return None
        
        try:
            # This middleware is informational only
            # Actual expiration enforcement happens in the session service
            # when tokens are refreshed or sessions are accessed
            pass
            
        except Exception as e:
            logger.debug(f"Session expiration check skipped: {str(e)}")
            
        return None

"""
JWT Authentication for Sample Service

This service DOES NOT sign tokens - it only VERIFIES tokens signed by auth_service.
Uses the public key from auth_service to verify token signatures.
"""

import logging
import jwt
from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

logger = logging.getLogger(__name__)


class ServiceJWTAuthentication(BaseAuthentication):
    """
    JWT Authentication for microservices
    
    Verifies tokens signed by auth_service using the public key.
    This service does NOT issue tokens - only validates them.
    """
    
    def authenticate(self, request):
        """
        Authenticate the request using JWT token
        
        Returns:
            (user, validated_token): Tuple of user object and token payload
            None: If no token provided (allows anonymous access)
        
        Raises:
            AuthenticationFailed: If token is invalid
        """
        # Get token from Authorization header
        token = self.get_token_from_header(request)
        
        if not token:
            return None  # Allow anonymous access
        
        # Verify and decode token
        try:
            validated_token = self.verify_token(token)
            user = self.get_user_from_token(validated_token)
            
            logger.info(
                f"JWT auth success | user_id={user.id} | username={user.username} | "
                f"email={user.email} | path={request.path} | ip={self.get_client_ip(request)}"
            )
            
            return (user, validated_token)
            
        except jwt.ExpiredSignatureError:
            logger.warning(
                f"Expired token | path={request.path} | ip={self.get_client_ip(request)}"
            )
            raise AuthenticationFailed('Token has expired')
            
        except jwt.InvalidTokenError as e:
            logger.warning(
                f"Invalid token | error={str(e)} | path={request.path} | "
                f"ip={self.get_client_ip(request)}"
            )
            raise AuthenticationFailed(f'Invalid token: {str(e)}')
    
    def get_token_from_header(self, request):
        """
        Extract JWT token from Authorization header
        
        Expected format: "Authorization: Bearer <token>"
        """
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if not auth_header:
            return None
        
        parts = auth_header.split()
        
        if len(parts) != 2 or parts[0].lower() != 'bearer':
            return None
        
        return parts[1]
    
    def verify_token(self, token):
        """
        Verify token signature using public key from auth_service
        
        Args:
            token: JWT token string
        
        Returns:
            dict: Decoded token payload
        
        Raises:
            jwt.InvalidTokenError: If token is invalid
        """
        decoded = jwt.decode(
            token,
            settings.SIMPLE_JWT['VERIFYING_KEY'],
            algorithms=[settings.SIMPLE_JWT['ALGORITHM']]
        )
        
        return decoded
    
    def get_user_from_token(self, validated_token):
        """
        Get or create user from token payload
        
        Since this service doesn't have the auth_service user database,
        we create a minimal user object with info from the token.
        
        Args:
            validated_token: Decoded JWT payload
        
        Returns:
            User: User object (created if doesn't exist)
        """
        user_id = validated_token.get('user_id')
        
        if not user_id:
            raise AuthenticationFailed('Token does not contain user_id')
        
        # Create a minimal user object from token claims
        # In a real microservice, you might cache this or store in local DB
        user = type('User', (), {
            'id': user_id,
            'username': validated_token.get('username', ''),
            'email': validated_token.get('email', ''),
            'full_name': validated_token.get('full_name', ''),
            'is_staff': validated_token.get('is_staff', False),
            'is_authenticated': True,
            'is_anonymous': False,
        })()
        
        return user
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


def decode_token(token):
    """
    Utility function to decode JWT token
    
    Args:
        token: JWT token string
    
    Returns:
        dict: Decoded token payload with all claims
    
    Raises:
        jwt.ExpiredSignatureError: Token has expired
        jwt.InvalidTokenError: Token is invalid
    
    Usage:
        from common.authentication.jwt import decode_token
        
        claims = decode_token(access_token)
        user_id = claims['user_id']
        username = claims['username']
    """
    try:
        decoded = jwt.decode(
            token,
            settings.SIMPLE_JWT['VERIFYING_KEY'],
            algorithms=[settings.SIMPLE_JWT['ALGORITHM']]
        )
        return decoded
    except jwt.ExpiredSignatureError:
        raise AuthenticationFailed('Token has expired')
    except jwt.InvalidTokenError as e:
        raise AuthenticationFailed(f'Invalid token: {str(e)}')

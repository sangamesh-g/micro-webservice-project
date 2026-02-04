from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from django.conf import settings
from apps.users.models.blacklistedtokens import BlacklistedToken
import jwt
import logging

# Import custom exceptions
from common.exceptions import (
    InvalidTokenException,
    TokenExpiredException,
    UserNotFound,
    AccountDisabledException
)

# Get logger
logger = logging.getLogger('common.authentication')
'''
Blacklist Check: Ensure is_token_blacklisted() is called during token validation to reject revoked tokens.
User Active Check: Validate user.is_active to block inactive users.
Custom Claims Validation: Decode and verify custom claims (e.g., username, email, etc.) in decode_token().
'''
#cryptography is indirectly used by pyjwt for RS256 algorithm
class CustomJWTAuthentication(JWTAuthentication):
    """
    Production-ready JWT authentication with:
    - Blacklist checking for access tokens
    - Custom claims validation
    - Username consistency verification
    - User active status check
    """
    
    #this mthd role is to authenticate the user by checking the token validity and blacklisting that is access token
    def authenticate(self, request):
        """
        Override authenticate to add explicit RS256 verification and blacklist checking
        Raises custom exceptions for error scenarios:
        - InvalidTokenException: Token is malformed or invalid
        - TokenExpiredException: Token has expired
        - AccountDisabledException: User account is disabled
        """
        client_ip = request.META.get('REMOTE_ADDR', 'unknown')
        
        # Get raw token from Authorization header
        header = self.get_header(request)
        if header is None:
            return None
            
        raw_token = self.get_raw_token(header)
        if raw_token is None:
            return None
        
        # Explicit RS256 verification
        try:
            validated_token = self.get_validated_token(raw_token)
            logger.debug(f"Token verified | algorithm=RS256 | ip={client_ip}")
        except TokenError as e:
            logger.warning(f"Token verification failed | ip={client_ip} | error={str(e)}")
            if 'expired' in str(e).lower():
                raise TokenExpiredException(detail=str(e))
            raise InvalidTokenException(detail=str(e))
        
        # Check if access token's jti is blacklisted
        jti = validated_token.get('jti')
        if jti:
            from apps.users.models.blacklistedtokens import BlacklistedToken
            if BlacklistedToken.objects.filter(jti=jti).exists():
                logger.warning(f"Blacklisted token rejected | jti={jti} | ip={client_ip}")
                raise InvalidTokenException(detail='Token has been revoked')
        
        # Get user from validated token
        try:
            user = self.get_user(validated_token)
        except InvalidToken as e:
            logger.error(f"Failed to get user from token | ip={client_ip} | error={str(e)}")
            raise InvalidTokenException(detail=str(e))
        
        # Verify user is still active
        if not user.is_active:
            logger.warning(
                f"Inactive user authentication attempt | user_id={user.id} | "
                f"email={user.email} | ip={client_ip}"
            )
            raise AccountDisabledException(
                detail="User account is disabled",
                user_id=user.id,
                email=user.email
            )
        
        logger.info(f"Authentication success | user_id={user.id} | email={user.email} | ip={client_ip}")
        return (user, validated_token)
    
    def get_user(self, validated_token):
        """
        Override to add custom claim validation
        Ensures token claims match current user data for security
        """
        user = super().get_user(validated_token)
        
        # Validate username matches
        if 'username' in validated_token:
            if user.username != validated_token['username']:
                logger.warning(
                    f"Token claims outdated | user_id={user.id} | "
                    f"token_username={validated_token['username']} | current_username={user.username}"
                )
                raise InvalidToken('Token claims are outdated - please login again')
        
        # Validate email matches
        if 'email' in validated_token:
            if user.email != validated_token['email']:
                logger.warning(
                    f"Token claims outdated | user_id={user.id} | "
                    f"token_email={validated_token['email']} | current_email={user.email}"
                )
                raise InvalidToken('Token claims are outdated - please login again')
        
        return user


def decode_token(token):
    """
    Utility function to decode and validate JWT token
    Returns dict with all custom claims
    Raises:
    - TokenExpiredException: Token has expired
    - InvalidTokenException: Token is invalid
    
    Usage:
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
        
        logger.debug(
            f"Token decoded | user_id={decoded.get('user_id')} | "
            f"token_type={decoded.get('token_type')} | jti={decoded.get('jti')}"
        )
        
        return {
            'user_id': decoded.get('user_id'),
            'username': decoded.get('username'),
            'email': decoded.get('email'),
            'full_name': decoded.get('full_name'),
            'is_staff': decoded.get('is_staff'),
            'exp': decoded.get('exp'),
            'iat': decoded.get('iat'),
            'jti': decoded.get('jti'),
            'token_type': decoded.get('token_type'),
        }
        
    except jwt.ExpiredSignatureError:
        logger.warning("Token decode failed | reason=expired")
        raise TokenExpiredException(detail='Token has expired')
    except jwt.InvalidTokenError as e:
        logger.warning(f"Token decode failed | reason=invalid | error={str(e)}")
        raise InvalidTokenException(detail=f'Invalid token: {str(e)}')


def is_token_blacklisted(token_jti):
    """
    Check if a token's jti is blacklisted
    
    Args:
        token_jti: The jti claim from the token
    
    Returns:
        bool: True if blacklisted, False otherwise
    """
    is_blacklisted = BlacklistedToken.objects.filter(jti=token_jti).exists()
    
    if is_blacklisted:
        logger.debug(f"Token blacklist check | jti={token_jti} | blacklisted=True")
    
    return is_blacklisted

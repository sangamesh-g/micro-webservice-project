from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from django.conf import settings
from apps.users.models.blacklistedtokens import BlacklistedToken
import jwt
'''
Blacklist Check: Ensure is_token_blacklisted() is called during token validation to reject revoked tokens.
User Active Check: Validate user.is_active to block inactive users.
Custom Claims Validation: Decode and verify custom claims (e.g., username, email, etc.) in decode_token().
'''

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
        Override authenticate to add blacklist checking
        """
        # Call parent authenticate which validates signature and expiration
        result = super().authenticate(request)
        
        if result is None:
            return None
        
        user, validated_token = result
        
        # Check if access token's jti is blacklisted
        jti = validated_token.get('jti')
        if jti:
            from apps.users.models.blacklistedtokens import BlacklistedToken
            if BlacklistedToken.objects.filter(jti=jti).exists():
                raise InvalidToken('Token has been revoked')
        
        # Verify user is still active
        if not user.is_active:
            raise InvalidToken('User account is disabled')
        
        return user, validated_token
    
    def get_user(self, validated_token):
        """
        Override to add custom claim validation
        Ensures token claims match current user data for security
        """
        user = super().get_user(validated_token)
        
        # Validate username matches (prevents stale tokens after username change)
        if 'username' in validated_token:
            if user.username != validated_token['username']:
                raise InvalidToken('Token claims are outdated - please login again')
        
        # Validate email matches (security measure)
        if 'email' in validated_token:
            if user.email != validated_token['email']:
                raise InvalidToken('Token claims are outdated - please login again')
        
        return user


def decode_token(token):
    """
    Utility function to decode and validate JWT token
    Returns dict with all custom claims
    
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
        raise TokenError('Token has expired')
    except jwt.InvalidTokenError as e:
        raise InvalidToken(f'Invalid token: {str(e)}')


def is_token_blacklisted(token_jti):
    """
    Check if a token's jti is blacklisted
    
    Args:
        token_jti: The jti claim from the token
    
    Returns:
        bool: True if blacklisted, False otherwise
    """
    return BlacklistedToken.objects.filter(jti=token_jti).exists()

from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from django.conf import settings
from apps.users.models.blacklistedtokens import BlacklistedToken
import jwt
# import logging

# Import custom exceptions
from common.exceptions import (
    InvalidTokenException,
    TokenExpiredException,
    UserNotFound,
    AccountDisabledException
)

# Get loggers
# logger = logging.getLogger('common.authentication')
# security_logger = logging.getLogger('apps.users.authentication')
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
        print(f"===============================")
        print("revoked CustomJWTAuthentication.authenticate")

        client_ip = request.META.get('REMOTE_ADDR', 'unknown')
        print(f"🌐 [CLIENT IP] Request from IP: {client_ip}")
        
        # Get raw token from Authorization header
        header = self.get_header(request)
        if header is None:
            print(f"❌ [NO HEADER] No Authorization header found")
            return None
            
        raw_token = self.get_raw_token(header)
        if raw_token is None:
            print(f"❌ [NO TOKEN] No Bearer token found in header")
            return None
            
        print(f"🎫 [RAW TOKEN] Bearer token extracted from header")
        
        # Explicit RS256 verification with detailed logging
        print(f"🔐 [RS256 VERIFY] Starting RS256 signature verification...")
        print(f"📄 [ALGORITHM] Using algorithm: {settings.SIMPLE_JWT['ALGORITHM']}")
        print(f"🔑 [VERIFYING KEY] Using PUBLIC KEY for verification")
        
        try:
            # This does the actual RS256 signature verification
            validated_token = self.get_validated_token(raw_token)
            print(f"✅ [RS256 SUCCESS] Token signature verified with RS256")
            print(f"✅ [EXPIRY VALID] Token expiration validated")
            print(f"✅ [STRUCTURE VALID] Token structure validated")
        except TokenError as e:
            print(f"❌ [RS256 FAILED] Token verification failed: {str(e)}")
            if 'expired' in str(e).lower():
                raise TokenExpiredException(detail=str(e))
            raise InvalidTokenException(detail=str(e))
        
        # Check if access token's jti is blacklisted AFTER successful RS256 verification
        jti = validated_token.get('jti')
        if jti:
            print(f"🔑 [TOKEN JTI] ACCESS TOKEN JTI: {jti}")
            print(f"🛡️ [BLACKLIST CHECK] Checking if ACCESS TOKEN is blacklisted...")
            from apps.users.models.blacklistedtokens import BlacklistedToken
            if BlacklistedToken.objects.filter(jti=jti).exists():
                print(f"❌ [BLACKLISTED] ACCESS TOKEN is blacklisted - rejecting request")
                raise InvalidTokenException(detail='Token has been revoked')
            print(f"✅ [NOT BLACKLISTED] ACCESS TOKEN is not blacklisted")
        
        # Get user from validated token
        try:
            user = self.get_user(validated_token)
        except InvalidToken as e:
            print(f"❌ [USER ERROR] Failed to get user: {str(e)}")
            raise InvalidTokenException(detail=str(e))
        
        # Verify user is still active
        print(f"👤 [USER CHECK] Verifying user account status...")
        if not user.is_active:
            print(f"❌ [USER INACTIVE] User account is disabled: {user.email}")
            raise AccountDisabledException(
                detail="User account is disabled",
                user_id=user.id,
                email=user.email
            )
        print(f"✅ [USER ACTIVE] User account is active: {user.email}")
        
        print(f"🎯 [AUTH SUCCESS] Complete JWT authentication successful for: {user.email}")
        return (user, validated_token)
    
    def get_user(self, validated_token):
        """
        Override to add custom claim validation
        Ensures token claims match current user data for security
        """
        print(f"===============================")
        print("revoked CustomJWTAuthentication.get_user")
        print(f"👤 [GET USER] Retrieving user from validated token claims")
        
        user = super().get_user(validated_token)
        print(f"✅ [USER FOUND] User retrieved: {user.email}")
        
        # Validate username matches (prevents stale tokens after username change)
        print(f"🔍 [CLAIM VALIDATION] Validating custom claims against current user data...")
        
        if 'username' in validated_token:
            token_username = validated_token['username']
            current_username = user.username
            print(f"🏷️ [USERNAME CHECK] Token username: '{token_username}' vs Current: '{current_username}'")
            if user.username != validated_token['username']:
                print(f"❌ [USERNAME MISMATCH] Username claim outdated - rejecting token")
                raise InvalidToken('Token claims are outdated - please login again')
            print(f"✅ [USERNAME MATCH] Username claim is current")
        
        # Validate email matches (security measure)
        if 'email' in validated_token:
            token_email = validated_token['email']
            current_email = user.email
            print(f"📬 [EMAIL CHECK] Token email: '{token_email}' vs Current: '{current_email}'")
            if user.email != validated_token['email']:
                print(f"❌ [EMAIL MISMATCH] Email claim outdated - rejecting token")
                raise InvalidToken('Token claims are outdated - please login again')
            print(f"✅ [EMAIL MATCH] Email claim is current")
        
        print(f"✅ [CLAIMS VALID] All custom claims match current user data")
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
    print("revoked decode_token")
    print(f"🔓 [DECODE START] Decoding JWT token...")
    print(f"🔑 [CRYPTO] Using VERIFYING_KEY for signature validation")
    print(f"📄 [ALGORITHM] Using algorithm: {settings.SIMPLE_JWT['ALGORITHM']}")
    
    try:
        decoded = jwt.decode(
            token,
            settings.SIMPLE_JWT['VERIFYING_KEY'],
            algorithms=[settings.SIMPLE_JWT['ALGORITHM']]
        )
        
        print(f"✅ [DECODE SUCCESS] Token decoded successfully")
        print(f"🔑 [TOKEN TYPE] Token type: {decoded.get('token_type', 'unknown')}")
        print(f"👤 [USER ID] User ID: {decoded.get('user_id')}")
        print(f"🔑 [JTI] Token JTI: {decoded.get('jti')}")
        print(f"⏰ [EXPIRY] Token expires at: {decoded.get('exp')}")
        print(f"🔖 [ISSUED] Token issued at: {decoded.get('iat')}")
        
        # Show custom claims
        custom_claims = {
            'username': decoded.get('username'),
            'email': decoded.get('email'),
            'full_name': decoded.get('full_name'),
            'is_staff': decoded.get('is_staff')
        }
        print(f"✨ [CUSTOM CLAIMS] Custom claims found:")
        for claim, value in custom_claims.items():
            if value is not None:
                print(f"   - {claim}: {value}")
        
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
        print(f"❌ [EXPIRED] Token has expired")
        raise TokenExpiredException(detail='Token has expired')
    except jwt.InvalidTokenError as e:
        print(f"❌ [INVALID] Invalid token: {str(e)}")
        raise InvalidTokenException(detail=f'Invalid token: {str(e)}')


def is_token_blacklisted(token_jti):
    """
    Check if a token's jti is blacklisted
    
    Args:
        token_jti: The jti claim from the token
    
    Returns:
        bool: True if blacklisted, False otherwise
    """
    print("revoked is_token_blacklisted")
    print(f"🛡️ [BLACKLIST CHECK] Checking if JTI is blacklisted: {token_jti}")
    
    is_blacklisted = BlacklistedToken.objects.filter(jti=token_jti).exists()
    
    if is_blacklisted:
        print(f"❌ [BLACKLISTED] JTI {token_jti} found in blacklist")
    else:
        print(f"✅ [NOT BLACKLISTED] JTI {token_jti} not found in blacklist")
    
    return is_blacklisted

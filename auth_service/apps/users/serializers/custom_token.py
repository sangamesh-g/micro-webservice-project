from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
from django.contrib.auth import authenticate, get_user_model
from ..models.refresh_token import RefreshTokenRecord
from ..models.blacklistedtokens import BlacklistedToken

User = get_user_model()


def _create_token_with_claims(user):
    """
    Internal helper: Create refresh token with custom claims
    Returns a RefreshToken instance
    """
    token = RefreshToken.for_user(user)
    
    # Add custom claims
    token['username'] = user.username
    token['email'] = user.email
    token['full_name'] = user.full_name
    token['is_staff'] = user.is_staff
    
    print("the generated refresh token is ",token)
    return token


def login_user(user):
    """
    Authenticate and generate tokens for a user.
    Used by LoginView.
    
    Args:
        user: User instance (already authenticated)
    
    Returns:
        dict: {'access': str, 'refresh': str}
    
    Raises:
        InvalidToken: If user is not active
    """
    # Validate user is active
    if not user.is_active:
        raise InvalidToken("User account is disabled")
    
    # Generate tokens with custom claims
    refresh = _create_token_with_claims(user)
    
    # Track refresh token for rotation
    RefreshTokenRecord.objects.create(
        jti=refresh['jti'],
        user_id=user.id,
        is_active=True
    )
    
    return {
        'access': str(refresh.access_token),
        'refresh': str(refresh)
    }


def refresh_user_tokens(refresh_token_str):
    """
    Refresh tokens with rotation and blacklist checking.
    Enforces one-time use refresh tokens and returns fresh claims.
    
    Args:
        refresh_token_str: Refresh token string
    
    Returns:
        dict: {'access': str, 'refresh': str}
    
    Raises:
        TokenError: If token is invalid, blacklisted, or already used
    """
    try:
        refresh = RefreshToken(refresh_token_str)
    except Exception as e:
        raise TokenError(f"Invalid refresh token: {str(e)}")
    
    jti = refresh['jti']
    user_id = refresh['user_id']
    
    # 1️⃣ BLACKLIST CHECK
    if BlacklistedToken.objects.filter(jti=jti).exists():
        raise TokenError("Token has been revoked - please login again")
    
    # 2️⃣ ROTATION CHECK - One-time use
    record = RefreshTokenRecord.objects.filter(
        jti=jti,
        is_active=True
    ).first()
    
    if not record:
        raise TokenError("Refresh token already used or invalid - possible replay attack")
    
    # 3️⃣ INVALIDATE OLD TOKEN
    record.is_active = False
    record.save(update_fields=['is_active'])
    
    # 4️⃣ GET FRESH USER DATA
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        raise TokenError("User not found")
    
    if not user.is_active:
        raise TokenError("User account is disabled")
    
    # 5️⃣ GENERATE NEW TOKENS with fresh claims
    new_refresh = _create_token_with_claims(user)
    
    # 6️⃣ TRACK NEW REFRESH TOKEN
    RefreshTokenRecord.objects.create(
        jti=new_refresh['jti'],
        user_id=user.id,
        is_active=True
    )
    
    return {
        'refresh': str(new_refresh),
        'access': str(new_refresh.access_token),
    }


def get_tokens_for_user(user):
    """
    Generate tokens for user registration.
    Used by RegisterView.
    
    Args:
        user: User instance
    
    Returns:
        dict: {'access': str, 'refresh': str}
    
    Raises:
        InvalidToken: If user is not active
    """
    if not user.is_active:
        raise InvalidToken("Cannot issue tokens for inactive user")
    
    # Generate tokens with custom claims
    refresh = _create_token_with_claims(user)
    
    # Track refresh token
    RefreshTokenRecord.objects.create(
        jti=refresh['jti'],
        user_id=user.id,
        is_active=True
    )
    
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


def logout_user(refresh_token_str, access_token_str=None):
    """
    Logout helper - blacklists tokens
    """
    from rest_framework_simplejwt.tokens import AccessToken
    
    try:
        refresh = RefreshToken(refresh_token_str)
        refresh_jti = refresh['jti']
        
        # Blacklist refresh token
        BlacklistedToken.objects.get_or_create(jti=refresh_jti)
        
        # Mark inactive in rotation table
        RefreshTokenRecord.objects.filter(
            jti=refresh_jti,
            is_active=True
        ).update(is_active=False)
        
    except Exception:
        pass
    
    # Blacklist access token if provided
    if access_token_str:
        try:
            access = AccessToken(access_token_str)
            BlacklistedToken.objects.get_or_create(jti=access['jti'])
        except Exception:
            pass

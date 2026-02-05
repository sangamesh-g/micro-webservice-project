from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
from django.contrib.auth import authenticate, get_user_model
# import logging
from ..models.refresh_token import RefreshTokenRecord
from ..models.blacklistedtokens import BlacklistedToken

User = get_user_model()

# Get loggers
# logger = logging.getLogger('apps.users.services')
# auth_logger = logging.getLogger('apps.users.authentication')
# security_logger = logging.getLogger('apps.users.authentication')


def _create_token_with_claims(user):
    """
    Internal helper: Create refresh token with custom claims
    Returns a RefreshToken instance
    """
    print("revoked _create_token_with_claims")
    print(f"🔧 [TOKEN CREATION] Creating REFRESH TOKEN for user: {user.email}")
    
    token = RefreshToken.for_user(user)
    print(f"📝 [TOKEN TYPE] Generated: REFRESH TOKEN (contains access token inside)")
    
    # Add custom claims
    token['username'] = user.username
    token['email'] = user.email
    token['full_name'] = user.full_name
    token['is_staff'] = user.is_staff
    
    print(f"✨ [CLAIMS ADDED] Custom claims added to REFRESH TOKEN:")
    print(f"   - username: {user.username}")
    print(f"   - email: {user.email}")
    print(f"   - full_name: {user.full_name}")
    print(f"   - is_staff: {user.is_staff}")
    print(f"🔑 [TOKEN JTI] REFRESH TOKEN JTI: {token['jti']}")
    
    return token


def login_user(user, request=None):
    """
    Authenticate and generate tokens for a user.
    Used by LoginView.
    
    Args:
        user: User instance (already authenticated)
        request: HTTP request object for extracting IP
    
    Returns:
        dict: {'access': str, 'refresh': str, 'session_id': str}
    
    Raises:
        InvalidToken: If user is not active
    """
    print("revoked login_user")
    print(f"🚪 [LOGIN START] Starting login process for user: {user.email}")
    
    # Validate user is active
    if not user.is_active:
        print(f"❌ [LOGIN FAILED] User account disabled: {user.email}")
        raise InvalidToken("User account is disabled")
    
    print(f"✅ [USER VALIDATION] User is active: {user.email}")
    
    # Generate tokens with custom claims
    refresh = _create_token_with_claims(user)
    
    # Extract access token from refresh token
    access_token = refresh.access_token
    print(f"🔓 [ACCESS TOKEN] Generated ACCESS TOKEN from REFRESH TOKEN")
    print(f"🔑 [ACCESS JTI] ACCESS TOKEN JTI: {access_token['jti']}")
    
    # Track refresh token for rotation
    RefreshTokenRecord.objects.create(
        jti=refresh['jti'],
        user_id=user.id,
        is_active=True
    )
    print(f"📊 [TRACKING] REFRESH TOKEN tracked in database for rotation")
    
    # Create user session
    from ..services.session_service import create_user_session
    session = create_user_session(
        user=user,
        refresh_token_jti=refresh['jti'],
        request=request
    )
    print(f"🔐 [SESSION] User session created: {session.id}")
    
    print(f"🎯 [LOGIN SUCCESS] Both tokens generated successfully for: {user.email}")
    print(f"📦 [RETURN] Returning ACCESS TOKEN + REFRESH TOKEN pair")
    
    return {
        'access': str(refresh.access_token),
        'refresh': str(refresh),
        'session_id': str(session.id)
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
    print("revoked refresh_user_tokens")
    print(f"🔄 [REFRESH START] Starting token refresh process")
    print(f"📥 [INPUT TOKEN] Received REFRESH TOKEN for validation")
    
    try:
        refresh = RefreshToken(refresh_token_str)
        print(f"✅ [TOKEN DECODE] REFRESH TOKEN decoded successfully")
    except Exception as e:
        print(f"❌ [DECODE FAILED] REFRESH TOKEN decode failed: {str(e)}")
        raise TokenError(f"Invalid refresh token: {str(e)}")
    
    jti = refresh['jti']
    user_id = refresh['user_id']
    
    print(f"🔑 [TOKEN INFO] REFRESH TOKEN JTI: {jti}")
    print(f"👤 [USER INFO] User ID from token: {user_id}")
    
    # 1️⃣ BLACKLIST CHECK
    print(f"🛡️ [BLACKLIST CHECK] Checking if REFRESH TOKEN is blacklisted...")
    if BlacklistedToken.objects.filter(jti=jti).exists():
        print(f"❌ [BLACKLISTED] REFRESH TOKEN is blacklisted - rejecting")
        raise TokenError("Token has been revoked - please login again")
    print(f"✅ [NOT BLACKLISTED] REFRESH TOKEN is not blacklisted")
    
    # 2️⃣ ROTATION CHECK - One-time use
    print(f"🔄 [ROTATION CHECK] Checking one-time use for REFRESH TOKEN...")
    record = RefreshTokenRecord.objects.filter(
        jti=jti,
        is_active=True
    ).first()
    
    if not record:
        print(f"❌ [ALREADY USED] REFRESH TOKEN already used or invalid - possible replay attack")
        raise TokenError("Refresh token already used or invalid - possible replay attack")
    print(f"✅ [FIRST USE] REFRESH TOKEN is valid for one-time use")
    
    # 3️⃣ INVALIDATE OLD TOKEN
    print(f"🗑️ [INVALIDATE] Marking old REFRESH TOKEN as inactive...")
    record.is_active = False
    record.save(update_fields=['is_active'])
    print(f"✅ [INVALIDATED] Old REFRESH TOKEN marked as inactive")
    
    # 4️⃣ GET FRESH USER DATA
    print(f"👤 [USER FETCH] Fetching fresh user data...")
    try:
        user = User.objects.get(id=user_id)
        print(f"✅ [USER FOUND] Fresh user data loaded: {user.email}")
    except User.DoesNotExist:
        print(f"❌ [USER NOT FOUND] User with ID {user_id} not found")
        raise TokenError("User not found")
    
    if not user.is_active:
        print(f"❌ [USER INACTIVE] User account is disabled: {user.email}")
        raise TokenError("User account is disabled")
    print(f"✅ [USER ACTIVE] User is active: {user.email}")
    
    # 5️⃣ GENERATE NEW TOKENS with fresh claims
    print(f"🔧 [NEW TOKENS] Generating new token pair with fresh claims...")
    new_refresh = _create_token_with_claims(user)
    
    # 6️⃣ TRACK NEW REFRESH TOKEN
    print(f"📊 [NEW TRACKING] Tracking new REFRESH TOKEN for rotation...")
    RefreshTokenRecord.objects.create(
        jti=new_refresh['jti'],
        user_id=user.id,
        is_active=True
    )
    print(f"✅ [TRACKED] New REFRESH TOKEN tracked in database")
    
    print(f"🎯 [REFRESH SUCCESS] Token refresh completed successfully")
    print(f"📦 [RETURN] Returning new ACCESS TOKEN + REFRESH TOKEN pair")
    
    return {
        'refresh': str(new_refresh),
        'access': str(new_refresh.access_token),
    }


def get_tokens_for_user(user, request=None):
    """
    Generate tokens for user registration.
    Used by RegisterView.
    
    Args:
        user: User instance
        request: HTTP request object for extracting IP
    
    Returns:
        dict: {'access': str, 'refresh': str, 'session_id': str}
    
    Raises:
        InvalidToken: If user is not active
    """
    print("revoked get_tokens_for_user")
    print(f"📝 [REGISTRATION] Starting token generation for registration: {user.email}")
    
    if not user.is_active:
        print(f"❌ [INACTIVE USER] Cannot issue tokens for inactive user: {user.email}")
        raise InvalidToken("Cannot issue tokens for inactive user")
    
    print(f"✅ [USER ACTIVE] User is active, proceeding with token generation")
    
    # Generate tokens with custom claims
    refresh = _create_token_with_claims(user)
    
    # Track refresh token
    print(f"📊 [TRACKING] Tracking REFRESH TOKEN for rotation...")
    RefreshTokenRecord.objects.create(
        jti=refresh['jti'],
        user_id=user.id,
        is_active=True
    )
    print(f"✅ [TRACKED] REFRESH TOKEN tracked for user registration")
    
    # Create user session
    from ..services.session_service import create_user_session
    session = create_user_session(
        user=user,
        refresh_token_jti=refresh['jti'],
        request=request
    )
    print(f"🔐 [SESSION] User session created: {session.id}")
    
    print(f"🎯 [REGISTRATION SUCCESS] Tokens generated for new user: {user.email}")
    print(f"📦 [RETURN] Returning ACCESS TOKEN + REFRESH TOKEN pair")
    
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
        'session_id': str(session.id)
    }


def logout_user(refresh_token_str, access_token_str=None):
    """
    Logout helper - blacklists tokens and deactivates session
    """
    from rest_framework_simplejwt.tokens import AccessToken
    print("revoked logout_user")
    print(f"🚪 [LOGOUT START] Starting logout process")
    print(f"🔒 [BLACKLIST] Blacklisting tokens for security...")
    
    try:
        refresh = RefreshToken(refresh_token_str)
        refresh_jti = refresh['jti']
        
        print(f"🔑 [REFRESH TOKEN] Processing REFRESH TOKEN JTI: {refresh_jti}")
        
        # Blacklist refresh token
        BlacklistedToken.objects.get_or_create(jti=refresh_jti)
        print(f"🛡️ [BLACKLISTED] REFRESH TOKEN added to blacklist")
        
        # Mark inactive in rotation table
        RefreshTokenRecord.objects.filter(
            jti=refresh_jti,
            is_active=True
        ).update(is_active=False)
        print(f"🗑️ [DEACTIVATED] REFRESH TOKEN marked as inactive in rotation table")
        
        # Deactivate session
        from ..services.session_service import deactivate_session_by_token_jti
        if deactivate_session_by_token_jti(refresh_jti):
            print(f"🔐 [SESSION] User session deactivated")
        
    except Exception as e:
        print(f"⚠️ [REFRESH FAILED] Failed to process REFRESH TOKEN: {str(e)}")
        pass
    
    # Blacklist access token if provided - CRITICAL for immediate logout security
    if access_token_str:
        print(f"🔓 [ACCESS TOKEN] Processing ACCESS TOKEN for blacklisting...")
        try:
            # Decode access token to get its JTI
            access = AccessToken(access_token_str)
            access_jti = access['jti']
            print(f"🔑 [ACCESS JTI] ACCESS TOKEN JTI: {access_jti}")
            
            # Add access token JTI to blacklist
            BlacklistedToken.objects.get_or_create(jti=access_jti)
            print(f"🛡️ [BLACKLISTED] ACCESS TOKEN added to blacklist")
            
            # Verify blacklisting worked
            if BlacklistedToken.objects.filter(jti=access_jti).exists():
                print(f"✅ [VERIFIED] ACCESS TOKEN blacklisting confirmed")
            else:
                print(f"❌ [ERROR] ACCESS TOKEN blacklisting failed")
                
        except Exception as e:
            print(f"⚠️ [ACCESS FAILED] Failed to process ACCESS TOKEN: {str(e)}")
            pass
    else:
        print(f"ℹ️ [NO ACCESS TOKEN] No ACCESS TOKEN provided for blacklisting")
    
    print(f"✅ [LOGOUT COMPLETE] Logout process completed - tokens secured")

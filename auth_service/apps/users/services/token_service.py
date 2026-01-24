from rest_framework_simplejwt.tokens import AccessToken, RefreshToken
from django.conf import settings
from datetime import timedelta
from ..models.blacklistedtokens import BlacklistedToken
from rest_framework_simplejwt.exceptions import TokenError
from ..models.refresh_token import RefreshTokenRecord
# You are NOT overriding any framework function.
# You are creating your own manual service-layer API that uses SimpleJWT internally.
'''
RefreshToken.for_user(user):
creates stateful refresh token
embeds user_id automatically
signs using your settings (HS256 / RS256)
refresh.access_token
derives new access token

guarantees:
new exp
new iat
new signature
'''


'''
4. Case A: “Without token service” (what you actually had)

Even if you think you didn’t have a token service, what you really had was:

Every service has:
- private key
- public key
- ability to sign
- ability to verify


So effectively:

auth == user-service == any-service


This is HS256-like behavior, even though the algorithm says RS256.

⚠️ This breaks the purpose of RS256.

5. Case B: “With token service” (real RS256 architecture)

Now the system becomes:

auth-service
  - has PRIVATE key
  - creates tokens

other services
  - only have PUBLIC key
  - can ONLY verify


Now answer this question carefully:

Can any other service create a token?

❌ No
✅ Only auth-service

That is the entire reason RS256 exists.
'''
#token servie and other setup are like boundaries btw jwt architecture

class TokenService:
    """
    Owns JWT lifecycle:
    - issue access + refresh
    - refresh access
    - embed claims
    """
    '''
    • JWT library (SimpleJWT) = cryptographic engine
    • TokenService = system’s token authority

    WHY TokenService?

    → Centralizes token creation & refresh
    → Prevents token logic inside views/serializers
    → Decouples business logic from JWT library
    → Single place to add/update JWT claims
    → Enables future changes (RS256, JWK, rotation) without refactoring views
    → Required for microservice auth consistency
    → Makes refresh / blacklist / rotation possible
    → Avoids framework default lock-in

    WITHOUT TokenService:
    View → JWT library → Token
    ❌ Tight coupling
    ❌ Scattered token logic
    ❌ Hard to evolve

    WITH TokenService:
    View → AuthService → TokenService → JWT library
    ✅ Clean separation
    ✅ Single responsibility
    ✅ Production-ready

    RULE:
    Libraries provide capability
    Services define policy

    TokenService ≠ re-implement JWT
    TokenService = own WHEN, WHY, WHAT claims, HOW tokens are used

    '''
   
    # ------------------------------------------------------------------
    # ISSUE TOKENS (LOGIN / REGISTER)
    # ------------------------------------------------------------------
    @staticmethod
    def issue_tokens(user):
        """
        Creates initial access + refresh tokens.
        Stores refresh token for rotation.
        """
        refresh = RefreshToken.for_user(user)

        # store refresh token (stateful)
        RefreshTokenRecord.objects.create(
            jti=refresh["jti"],
            user_id=user.id,
            is_active=True
        )

        return {
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        }

    # ------------------------------------------------------------------
    # ACCESS TOKEN ONLY (OPTIONAL / SERVICE TOKENS LATER)
    # ------------------------------------------------------------------
    @staticmethod
    def create_access_token(user):
        """
        Creates access-only token.
        Used later for service-to-service JWTs.
        """
        access = AccessToken.for_user(user)

        access["uid"] = str(user.id)
        access["email"] = user.email
        access["is_staff"] = user.is_staff

        return str(access)

    # ------------------------------------------------------------------
    # REFRESH TOKEN ROTATION
    # ------------------------------------------------------------------
    @staticmethod
    def refresh_tokens(refresh_token_str):
        """
        Rotates refresh token:
        - refresh token can be used only once
        - old refresh token is invalidated
        - new refresh + access token issued
        """
        refresh = RefreshToken(refresh_token_str)

        jti = refresh["jti"]
        user_id = refresh["user_id"]

        # 1️⃣ blacklist check (logout)
        if BlacklistedToken.objects.filter(jti=jti).exists():
            raise TokenError("Token revoked")

        # 2️⃣ rotation check
        record = RefreshTokenRecord.objects.filter(
            jti=jti,
            is_active=True
        ).first()

        if not record:
            raise TokenError("Refresh token invalid or already used")

        # 3️⃣ invalidate old refresh token
        record.is_active = False
        record.save(update_fields=["is_active"])

        # 4️⃣ issue new refresh token
        new_refresh = RefreshToken.for_user_id(user_id)

        RefreshTokenRecord.objects.create(
            jti=new_refresh["jti"],
            user_id=user_id,
            is_active=True
        )

        return {
            "access": str(new_refresh.access_token),
            "refresh": str(new_refresh)
        }

    # ------------------------------------------------------------------
    # LOGOUT
    # ------------------------------------------------------------------
    @staticmethod
    def logout(refresh_token_str):
        """
        Logout = blacklist refresh token permanently
        """
        refresh = RefreshToken(refresh_token_str)

        BlacklistedToken.objects.get_or_create(
            jti=refresh["jti"]
        )
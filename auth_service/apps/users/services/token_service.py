from rest_framework_simplejwt.tokens import AccessToken, RefreshToken
from django.conf import settings
from datetime import timedelta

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

    @staticmethod
    def issue_tokens(user):
        """
        Called on login / register
        """
        refresh = RefreshToken.for_user(user)

        # 🔹 Custom claims (VERY IMPORTANT)
        refresh["uid"] = str(user.id)
        refresh["email"] = user.email
        refresh["is_staff"] = user.is_staff

        access = refresh.access_token

        return {
            "access": str(access),
            "refresh": str(refresh),
        }

    @staticmethod
    def create_access_token(user):
        """
        Used if you ever want access-only tokens
        (service-to-service, internal jobs, etc.)
        """
        access = AccessToken.for_user(user)

        access["uid"] = str(user.id)
        access["email"] = user.email
        access["is_staff"] = user.is_staff

        return str(access)

    @staticmethod
    def refresh_access_token(refresh_token_str):
        """
        Called by /token/refresh endpoint
        """
        refresh = RefreshToken(refresh_token_str)
        access = refresh.access_token

        return {
            "access": str(access)
        }

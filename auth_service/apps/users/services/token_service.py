from rest_framework_simplejwt.tokens import AccessToken, RefreshToken
from django.conf import settings
from datetime import timedelta
from ..models.blacklistedtokens import BlacklistedToken
from rest_framework_simplejwt.exceptions import TokenError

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
        refresh = RefreshToken(refresh_token_str)

        if BlacklistedToken.objects.filter(jti=refresh["jti"]).exists():
            raise TokenError("Token revoked")

        return {"access": str(refresh.access_token)}


    @staticmethod
    def logout(refresh_token_str):
        refresh = RefreshToken(refresh_token_str)

        BlacklistedToken.objects.create(jti=refresh["jti"])
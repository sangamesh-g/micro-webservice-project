from django.contrib.auth import authenticate
from .token_service import TokenService
from django.core.exceptions import ValidationError

'''
• AuthService = authentication business logic layer
• Owns WHO can authenticate, not HOW tokens work

WHY AuthService?

→ Centralizes login / register rules
→ Keeps views thin (no business logic)
→ Separates credential validation from token creation
→ Easy to add OTP / SSO / social login later
→ Enforces user state checks (active, blocked, deleted)
→ Prevents direct DB/auth calls inside views
→ Makes auth logic reusable (API, CLI, cron, internal calls)

WITHOUT AuthService:
View → authenticate() → TokenService
❌ Fat views
❌ Logic duplication
❌ Hard to test

WITH AuthService:
View → AuthService → TokenService
✅ Clean architecture
✅ Single responsibility
✅ Scalable auth system

RULE:
AuthService decides IF user is allowed
TokenService decides WHAT tokens are issued
'''
class AuthService:
    """
    Owns authentication rules:
    - login
    - registration (optional)
    """

    @staticmethod
    def login(email, password):
        user = authenticate(email=email, password=password)

        if not user:
            raise ValidationError("Invalid credentials")

        if not user.is_active:
            raise ValidationError("User is inactive")

        return TokenService.issue_tokens(user)

from django.contrib.auth import authenticate, get_user_model
from django.core.exceptions import ValidationError

User = get_user_model()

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
    - login with email or username
    - registration (optional)
    """

    @staticmethod
    def login(identifier, password):
        """
        Login using email or username
        Args:
            identifier: email or username
            password: user password
        """
        user = None
        
        # Try to find user by email or username
        try:
            if '@' in identifier:
                # Looks like email
                user_obj = User.objects.get(email=identifier)
            else:
                # Looks like username
                user_obj = User.objects.get(username=identifier)
            
            # Authenticate using email as Django's USERNAME_FIELD
            user = authenticate(username=user_obj.email, password=password)
        except User.DoesNotExist:
            pass

        if not user:
            raise ValidationError("Invalid email/username or password")

        if not user.is_active:
            raise ValidationError("User is inactive")

        return TokenService.issue_tokens(user)

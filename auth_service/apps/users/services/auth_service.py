from django.contrib.auth import authenticate
from .token_service import TokenService
from django.core.exceptions import ValidationError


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

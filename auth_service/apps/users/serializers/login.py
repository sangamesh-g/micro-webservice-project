from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from django.db.models import Q

User = get_user_model()

class LoginSerializer(serializers.Serializer):
    identifier = serializers.CharField(help_text="Email or username")
    password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        identifier = attrs.get('identifier')
        password = attrs.get('password')
        
        if identifier and password:
            # Try to authenticate with email or username
            user = None
            
            # First try to find user by email or username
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
                raise serializers.ValidationError('Invalid email/username or password')
            
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled')
                
            attrs['user'] = user
            return attrs
        else:
            raise serializers.ValidationError('Must include email/username and password')


class RefreshTokenSerializer(serializers.Serializer):
    """
    Serializer for token refresh requests.
    Accepts a valid refresh token and returns new access and refresh tokens.
    """
    refresh = serializers.CharField(
        help_text="Valid JWT refresh token",
        write_only=True
    )


class LogoutRequestSerializer(serializers.Serializer):
    """
    Serializer for logout requests.
    Accepts a refresh token to blacklist along with optional access token.
    """
    refresh = serializers.CharField(
        help_text="JWT refresh token to blacklist"
    )

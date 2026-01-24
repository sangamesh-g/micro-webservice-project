from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Custom token serializer to add username field to JWT claims
    """
    #this returns tokens(access and refresh) with custom claims.but does change or generate tokens itself
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        
        # Add custom claims
        token['username'] = user.username
        token['email'] = user.email
        token['full_name'] = user.full_name
        token['is_staff'] = user.is_staff
        
        return token


# this completely generates tokens with custom claims
def get_tokens_for_user(user):
    """
    Helper function to generate tokens with custom claims
    """
    refresh = RefreshToken.for_user(user)
    
    # Add custom claims to both refresh and access tokens
    refresh['username'] = user.username
    refresh['email'] = user.email
    refresh['full_name'] = user.full_name
    refresh['is_staff'] = user.is_staff
    
    # Access token inherits claims from refresh token
    access = refresh.access_token
    
    return {
        'refresh': str(refresh),
        'access': str(access),
    }

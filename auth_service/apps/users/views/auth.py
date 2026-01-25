from rest_framework.views import APIView
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
from ..serializers.register import RegisterSerializer
from ..serializers.login import LoginSerializer
from ..serializers.custom_token import (
    login_user,
    refresh_user_tokens,
    get_tokens_for_user,
    logout_user
)
from rest_framework.renderers import JSONRenderer, BrowsableAPIRenderer


"""
JWT Authentication Flow:

1. LOGIN: 
   Client → LoginView → login_user() → JWT tokens with custom claims

2. REGISTER:
   Client → RegisterView → get_tokens_for_user() → JWT tokens with custom claims

3. REFRESH:
   Client → RefreshTokenView → refresh_user_tokens() → New tokens with fresh claims

4. LOGOUT:
   Client → LogoutView → logout_user() → Blacklist both tokens

All token logic is managed by custom functions in custom_token.py
"""


class LoginView(GenericAPIView):
    """
    User login - validates credentials and issues JWT tokens
    """
    permission_classes = []
    # adds html form only for post and get methods in browsable api
    serializer_class = LoginSerializer
    renderer_classes = [JSONRenderer, BrowsableAPIRenderer]
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            try:
                # Use login_user which handles everything
                tokens = login_user(user)
                return Response({
                    'message': 'Login successful',
                    'tokens': tokens,
                    'user': {
                        'id': str(user.id),
                        'email': user.email,
                        'username': user.username,
                        'full_name': user.full_name,
                        'is_staff': user.is_staff
                    }
                }, status=status.HTTP_200_OK)
                
            except Exception as e:
                return Response(
                    {'detail': f'Login failed: {str(e)}'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RegisterView(GenericAPIView):
    """
    User registration - creates account and issues JWT tokens
    """
    permission_classes = []
    serializer_class = RegisterSerializer
    renderer_classes = [JSONRenderer, BrowsableAPIRenderer]
    

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.save()
            
            try:
                # Use get_tokens_for_user which handles everything
                tokens = get_tokens_for_user(user)
                return Response({
                    'message': 'Registration successful',
                    'tokens': tokens,
                    'user': {
                        'id': str(user.id),
                        'email': user.email,
                        'username': user.username,
                        'full_name': user.full_name,
                        'is_staff': user.is_staff
                    }
                }, status=status.HTTP_201_CREATED)
                
            except Exception as e:
                user.delete()  # cleanup if token generation fails
                return Response(
                    {'detail': f'Registration failed: {str(e)}'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RefreshTokenView(APIView):
    """
    Token refresh - validates refresh token and issues new tokens
    """
    permission_classes = []
    renderer_classes = [JSONRenderer, BrowsableAPIRenderer]
    
    def post(self, request):
        refresh_token = request.data.get('refresh')
        
        if not refresh_token:
            return Response(
                {'detail': 'Refresh token is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Use refresh_user_tokens which handles everything
            tokens = refresh_user_tokens(refresh_token)
            return Response({
                'message': 'Token refreshed successfully',
                'access': tokens['access'],
                'refresh': tokens['refresh']
            }, status=status.HTTP_200_OK)
            
        except TokenError as e:
            return Response(
                {'detail': str(e)},
                status=status.HTTP_401_UNAUTHORIZED
            )
        except InvalidToken as e:
            return Response(
                {'detail': str(e)},
                status=status.HTTP_401_UNAUTHORIZED
            )
        except Exception as e:
            return Response(
                {'detail': f'Token refresh failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class LogoutView(APIView):
    """
    User logout - blacklists both refresh and access tokens
    Provides immediate token revocation for enhanced security
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        
        if not refresh_token:
            return Response(
                {"detail": "Refresh token is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Extract access token from Authorization header
            access_token = None
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            if auth_header.startswith('Bearer '):
                access_token = auth_header.split(' ')[1]
            
            # Use logout helper from custom_token
            logout_user(refresh_token, access_token)
            
            return Response(
                {"message": "Logout successful - all tokens revoked"},
                status=status.HTTP_200_OK
            )
            
        except Exception as e:
            return Response(
                {"detail": f"Logout failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

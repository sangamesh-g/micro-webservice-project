from rest_framework.views import APIView
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.exceptions import TokenError
from ..services.token_service import TokenService
from ..serializers.login import LoginSerializer
from ..serializers.register import RegisterSerializer
from rest_framework.renderers import JSONRenderer, BrowsableAPIRenderer

'''
Login flow with AuthService and TokenService
Request                                 User → POST /login
  ↓
View (HTTP only)
  ↓
AuthService.login()
    ↓
TokenService.issue_tokens()
    ↓
JWT library signs tokens
    ↓
Response {access, refresh}
'''


"""
• Views = HTTP boundary layer
• Handles request → response only

RESPONSIBILITIES:

→ Accept HTTP request
→ Validate input via serializers
→ Call AuthService / TokenService
→ Return HTTP response
→ Handle HTTP errors & status codes

WHAT VIEWS MUST NOT DO:

❌ Authenticate users directly
❌ Generate or verify tokens
❌ Contain business rules
❌ Access JWT library directly

FLOW:
Client → View → Service → Response

BENEFITS:

→ Thin & readable views
→ Easy to change transport (REST → GraphQL)
→ Consistent API behavior
→ Better testing & debugging

RULE:
Views talk HTTP
Services talk business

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
                tokens = TokenService.issue_tokens(user)
                return Response({
                    'message': 'Login successful',
                    'tokens': tokens,
                    'user': {
                        'id': str(user.id),
                        'email': user.email,
                        'full_name': user.full_name,
                        'is_staff': user.is_staff
                    }
                }, status=status.HTTP_200_OK)
                
            except Exception as e:
                return Response(
                    {'detail': 'Token generation failed'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RegisterView(APIView):
    """
    User registration - creates account and issues JWT tokens
    """
    permission_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.save()
            
            try:
                tokens = TokenService.issue_tokens(user)
                return Response({
                    'message': 'Registration successful',
                    'tokens': tokens,
                    'user': {
                        'id': str(user.id),
                        'email': user.email,
                        'full_name': user.full_name,
                        'is_staff': user.is_staff
                    }
                }, status=status.HTTP_201_CREATED)
                
            except Exception as e:
                user.delete()  # cleanup if token generation fails
                return Response(
                    {'detail': 'Registration failed'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RefreshTokenView(APIView):
    """
    Token refresh - rotates refresh token and issues new access token
    """
    permission_classes = []

    def post(self, request):
        refresh_token = request.data.get("refresh")

        if not refresh_token:
            return Response(
                {"detail": "Refresh token is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            tokens = TokenService.refresh_tokens(refresh_token)
            return Response({
                'message': 'Tokens refreshed successfully',
                'tokens': tokens
            }, status=status.HTTP_200_OK)
            
        except TokenError as e:
            return Response(
                {"detail": str(e)},
                status=status.HTTP_401_UNAUTHORIZED
            )
        except Exception as e:
            return Response(
                {"detail": "Token refresh failed"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class LogoutView(APIView):
    """
    User logout - blacklists refresh token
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
            TokenService.logout(refresh_token)
            return Response(
                {"message": "Logout successful"},
                status=status.HTTP_200_OK
            )
            
        except Exception as e:
            return Response(
                {"detail": "Logout failed"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

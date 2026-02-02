from rest_framework.views import APIView
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
from drf_spectacular.utils import extend_schema, OpenApiExample
# import logging
from ..serializers.register import RegisterSerializer
from ..serializers.login import LoginSerializer, LogoutRequestSerializer, RefreshTokenSerializer
from ..serializers.custom_token import (
    login_user,
    refresh_user_tokens,
    get_tokens_for_user,
    logout_user
)
from rest_framework.renderers import JSONRenderer, BrowsableAPIRenderer

# Get loggers
# logger = logging.getLogger('apps.users.views')
# auth_logger = logging.getLogger('apps.users.authentication')
# security_logger = logging.getLogger('apps.users.authentication')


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
    
    @extend_schema(
        operation_id='auth_login',
        summary='User Login',
        description='Authenticate user credentials and receive JWT access and refresh tokens',
        tags=['Authentication'],
        request=LoginSerializer,
        responses={
            200: {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string', 'description': 'Success message'},
                    'tokens': {
                        'type': 'object',
                        'properties': {
                            'access': {'type': 'string', 'description': 'JWT access token'},
                            'refresh': {'type': 'string', 'description': 'JWT refresh token'}
                        }
                    },
                    'user': {
                        'type': 'object',
                        'properties': {
                            'id': {'type': 'string', 'description': 'User ID'},
                            'email': {'type': 'string', 'description': 'User email'},
                            'username': {'type': 'string', 'description': 'Username'},
                            'full_name': {'type': 'string', 'description': 'User full name'},
                            'is_staff': {'type': 'boolean', 'description': 'Is staff status'}
                        }
                    }
                }
            },
            400: {
                'type': 'object',
                'properties': {
                    'identifier': {'type': 'array', 'items': {'type': 'string'}},
                    'password': {'type': 'array', 'items': {'type': 'string'}}
                }
            },
            500: {
                'type': 'object',
                'properties': {
                    'detail': {'type': 'string', 'description': 'Error message'}
                }
            }
        },
        examples=[
            OpenApiExample(
                'Login Request',
                summary='Example login request',
                description='Login with email and password',
                value={
                    'identifier': 'user@example.com',
                    'password': 'secure_password'
                },
                request_only=True,
            ),
            OpenApiExample(
                'Login Response',
                summary='Successful login response',
                description='Response with JWT tokens and user info',
                value={
                    'message': 'Login successful',
                    'tokens': {
                        'access': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9...',
                        'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9...'
                    },
                    'user': {
                        'id': '1',
                        'email': 'user@example.com',
                        'username': 'user',
                        'full_name': 'John Doe',
                        'is_staff': False
                    }
                },
                response_only=True,
            )
        ]
    )
    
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
    
    @extend_schema(
        operation_id='auth_register',
        summary='User Registration',
        description='Create a new user account and receive JWT access and refresh tokens',
        tags=['Authentication'],
        request=RegisterSerializer,
        responses={
            201: {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string', 'description': 'Success message'},
                    'tokens': {
                        'type': 'object',
                        'properties': {
                            'access': {'type': 'string', 'description': 'JWT access token'},
                            'refresh': {'type': 'string', 'description': 'JWT refresh token'}
                        }
                    },
                    'user': {
                        'type': 'object',
                        'properties': {
                            'id': {'type': 'string', 'description': 'User ID'},
                            'email': {'type': 'string', 'description': 'User email'},
                            'username': {'type': 'string', 'description': 'Username'},
                            'full_name': {'type': 'string', 'description': 'User full name'},
                            'is_staff': {'type': 'boolean', 'description': 'Is staff status'}
                        }
                    }
                }
            },
            400: {
                'type': 'object',
                'properties': {
                    'email': {'type': 'array', 'items': {'type': 'string'}},
                    'username': {'type': 'array', 'items': {'type': 'string'}},
                    'password': {'type': 'array', 'items': {'type': 'string'}}
                }
            },
            500: {
                'type': 'object',
                'properties': {
                    'detail': {'type': 'string', 'description': 'Error message'}
                }
            }
        },
        examples=[
            OpenApiExample(
                'Registration Request',
                summary='Example registration request',
                description='Register a new user with required information',
                value={
                    'email': 'newuser@example.com',
                    'username': 'newuser',
                    'password': 'secure_password',
                    'first_name': 'John',
                    'last_name': 'Doe'
                },
                request_only=True,
            ),
            OpenApiExample(
                'Registration Response',
                summary='Successful registration response',
                description='Response with JWT tokens and user info',
                value={
                    'message': 'Registration successful',
                    'tokens': {
                        'access': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9...',
                        'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9...'
                    },
                    'user': {
                        'id': '1',
                        'email': 'newuser@example.com',
                        'username': 'newuser',
                        'full_name': 'John Doe',
                        'is_staff': False
                    }
                },
                response_only=True,
            )
        ]
    )
    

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
    serializer_class = RefreshTokenSerializer
    renderer_classes = [JSONRenderer, BrowsableAPIRenderer]
    
    @extend_schema(
        operation_id='auth_refresh_token',
        summary='Refresh JWT Token',
        description='Exchange a valid refresh token for new access and refresh tokens',
        tags=['Authentication'],
        request=RefreshTokenSerializer,
        responses={
            200: {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string', 'description': 'Success message'},
                    'access': {'type': 'string', 'description': 'New JWT access token'},
                    'refresh': {'type': 'string', 'description': 'New JWT refresh token'}
                }
            },
            400: {
                'type': 'object',
                'properties': {
                    'detail': {'type': 'string', 'description': 'Refresh token is required'}
                }
            },
            401: {
                'type': 'object',
                'properties': {
                    'detail': {'type': 'string', 'description': 'Invalid or expired token'}
                }
            },
            500: {
                'type': 'object',
                'properties': {
                    'detail': {'type': 'string', 'description': 'Token refresh failed'}
                }
            }
        },
        examples=[
            OpenApiExample(
                'Refresh Request',
                summary='Token refresh request',
                value={'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9...'},
                request_only=True,
            ),
            OpenApiExample(
                'Refresh Response',
                summary='Successful refresh response',
                value={
                    'message': 'Token refreshed successfully',
                    'access': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9...',
                    'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9...'
                },
                response_only=True,
            )
        ]
    )
    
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
    
    Note: This endpoint does not require authentication to allow
    logout even when access token is expired or already blacklisted
    """
    permission_classes = []  # Public endpoint - no authentication required

    @extend_schema(
        operation_id='auth_logout',
        summary='User Logout',
        description='Blacklist JWT tokens to securely log out the user. This endpoint does not require authentication, allowing logout even when the access token is expired or already blacklisted. Optionally provide the access token in the Authorization header for additional security.',
        tags=['Authentication'],
        request=LogoutRequestSerializer,
        responses={
            200: {
                'type': 'object',
                'properties': {
                    'message': {'type': 'string', 'description': 'Logout success message'}
                }
            },
            400: {
                'type': 'object',
                'properties': {
                    'detail': {'type': 'string', 'description': 'Refresh token is required'}
                }
            },
            500: {
                'type': 'object',
                'properties': {
                    'detail': {'type': 'string', 'description': 'Logout failed'}
                }
            }
        },
        examples=[
            OpenApiExample(
                'Logout Request',
                summary='User logout request',
                value={'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9...'},
                request_only=True,
            ),
            OpenApiExample(
                'Logout Response',
                summary='Successful logout response',
                value={'message': 'Logout successful - all tokens revoked'},
                response_only=True,
            )
        ]
    )

    def post(self, request):
        refresh_token = request.data.get("refresh")
        
        if not refresh_token:
            return Response(
                {"detail": "Refresh token is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # Extract access token from Authorization header for immediate blacklisting
            access_token = None
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            if auth_header.startswith('Bearer '):
                access_token = auth_header.split(' ')[1]
                print(f"🔓 [LOGOUT] Access token extracted for blacklisting: {access_token[:20]}...")
            else:
                print("ℹ️ [LOGOUT] No Authorization header found - only refresh token will be blacklisted")
            
            # Use logout helper from custom_token - blacklists both tokens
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

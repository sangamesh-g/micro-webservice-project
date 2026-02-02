from rest_framework.views import APIView
from rest_framework.generics import GenericAPIView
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
# Import response utilities for consistent response formatting
from common.responses import APIResponse, AuthResponse, ValidationResponse, handle_exception_response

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
        """
        USER LOGIN ENDPOINT
        
        WHERE: POST /api/auth/login/
        WHEN: User provides email/username and password
        RESPONSE FLOW:
        1. Validate credentials using LoginSerializer
        2. Call login_user() to generate JWT tokens
        3. Return AuthResponse.login_success() with tokens and user data
        
        USES: AuthResponse.login_success(), AuthResponse.invalid_credentials()
        """
        serializer = LoginSerializer(data=request.data)
        
        # VALIDATION: Check if provided credentials are valid
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            try:
                # TOKEN GENERATION: Generate both access and refresh tokens
                tokens = login_user(user)
                
                # Prepare user data to return
                user_data = {
                    'id': str(user.id),
                    'email': user.email,
                    'username': user.username,
                    'full_name': user.full_name,
                    'is_staff': user.is_staff
                }
                
                # RETURN SUCCESS: Use AuthResponse for consistent formatting
                return AuthResponse.login_success(tokens=tokens, user_data=user_data)
                
            except Exception as e:
                # ERROR HANDLING: Use centralized exception handler
                return handle_exception_response(e, "user_login")
        
        # VALIDATION ERROR: Return validation errors using ValidationResponse
        return APIResponse.validation_error(
            message="Invalid login credentials",
            errors=serializer.errors
        )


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
        """
        USER REGISTRATION ENDPOINT
        
        WHERE: POST /api/auth/register/
        WHEN: User provides email, username, password and profile info
        RESPONSE FLOW:
        1. Validate registration data using RegisterSerializer
        2. Create new user account
        3. Call get_tokens_for_user() to generate JWT tokens
        4. Return AuthResponse.registration_success() with tokens and user data
        
        USES: AuthResponse.registration_success(), ValidationResponse.email_already_exists()
        """
        serializer = RegisterSerializer(data=request.data)
        
        # VALIDATION: Check if registration data is valid
        if serializer.is_valid():
            user = serializer.save()
            
            try:
                # TOKEN GENERATION: Generate tokens for newly created user
                tokens = get_tokens_for_user(user)
                
                # Prepare user data to return
                user_data = {
                    'id': str(user.id),
                    'email': user.email,
                    'username': user.username,
                    'full_name': user.full_name,
                    'is_staff': user.is_staff
                }
                
                # RETURN SUCCESS: Use AuthResponse for consistent formatting
                return AuthResponse.registration_success(tokens=tokens, user_data=user_data)
                
            except Exception as e:
                user.delete()  # cleanup if token generation fails
                # ERROR HANDLING: Use centralized exception handler
                return handle_exception_response(e, "user_registration")
        
        # VALIDATION ERROR: Return validation errors using ValidationResponse
        # Check if email already exists error
        if 'email' in serializer.errors:
            return ValidationResponse.email_already_exists()
        
        return APIResponse.validation_error(
            message="Registration validation failed",
            errors=serializer.errors
        )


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
        """
        TOKEN REFRESH ENDPOINT
        
        WHERE: POST /api/auth/refresh/
        WHEN: User provides a valid refresh token to get new access token
        RESPONSE FLOW:
        1. Extract refresh token from request body
        2. Validate token is provided (required field check)
        3. Call refresh_user_tokens() to generate new tokens
        4. Return AuthResponse.token_refresh_success() with new tokens
        
        ERROR SCENARIOS:
        - No refresh token provided → AuthResponse.token_required()
        - Invalid/expired token → AuthResponse.token_invalid()
        - Token has been blacklisted → AuthResponse.token_blacklisted()
        
        USES: AuthResponse.token_refresh_success(), AuthResponse.token_invalid()
        """
        refresh_token = request.data.get('refresh')
        
        # VALIDATION: Check if refresh token is provided
        if not refresh_token:
            return AuthResponse.token_required()
        
        try:
            # TOKEN REFRESH: Generate new access and refresh tokens
            tokens = refresh_user_tokens(refresh_token)
            
            # RETURN SUCCESS: Use AuthResponse for consistent formatting
            return AuthResponse.token_refresh_success(tokens=tokens)
            
        except TokenError:
            # TOKEN ERROR: Invalid or expired token
            return AuthResponse.token_invalid()
        except InvalidToken:
            # INVALID TOKEN: Could be blacklisted or tampered
            return AuthResponse.token_invalid()
        except Exception as e:
            # UNEXPECTED ERROR: Use centralized exception handler
            return handle_exception_response(e, "token_refresh")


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
        """
        USER LOGOUT ENDPOINT
        
        WHERE: POST /api/auth/logout/
        WHEN: User provides refresh token to revoke/blacklist
        RESPONSE FLOW:
        1. Extract refresh token from request body (required)
        2. Optionally extract access token from Authorization header
        3. Call logout_user() to blacklist both tokens
        4. Return AuthResponse.logout_success()
        
        ERROR SCENARIOS:
        - No refresh token provided → AuthResponse.token_required()
        - Token already blacklisted → Still return success (idempotent)
        - Database error blacklisting tokens → handle_exception_response()
        
        USES: AuthResponse.logout_success(), AuthResponse.token_required()
        IDEMPOTENT: Logout can be called multiple times safely
        """
        refresh_token = request.data.get("refresh")
        
        # VALIDATION: Check if refresh token is provided
        if not refresh_token:
            return AuthResponse.token_required()

        try:
            # Extract access token from Authorization header for blacklisting
            access_token = None
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            if auth_header.startswith('Bearer '):
                access_token = auth_header.split(' ')[1]
                print(f"🔓 [LOGOUT] Access token extracted for blacklisting: {access_token[:20]}...")
            else:
                print("ℹ️ [LOGOUT] No Authorization header found - only refresh token will be blacklisted")
            
            # TOKEN BLACKLIST: Blacklist both refresh and access tokens
            logout_user(refresh_token, access_token)
            
            # RETURN SUCCESS: Use AuthResponse for consistent formatting
            return AuthResponse.logout_success()
            
        except Exception as e:
            # ERROR HANDLING: Use centralized exception handler
            return handle_exception_response(e, "user_logout")

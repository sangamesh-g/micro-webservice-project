"""
Custom exceptions for consistent error handling across the API

WHERE IT WORKS:
- Views and ViewSets
- Serializers
- Authentication backends
- Permission classes
- Middleware
- Background tasks
- Signal handlers

WHEN TO USE:
- Authentication failures (invalid token, expired token, no token)
- Authorization failures (insufficient permissions)
- Validation errors (invalid data, field errors)
- Resource not found (404 scenarios)
- Business logic violations (duplicate profile, account disabled)
- Rate limiting exceeded
- External service failures

INTEGRATION:
- Exception handlers in settings.py
- Try/catch blocks in views
- Serializer validation methods
- Permission and authentication classes

BENEFITS:
- Standardized error responses via REST_FRAMEWORK['EXCEPTION_HANDLER']
- Automatic logging through custom exception handler
- Consistent error codes for frontend
- Easy debugging with detailed error messages
"""

from rest_framework.exceptions import APIException
from rest_framework import status
import logging

logger = logging.getLogger('common.exceptions')


# =============================================================================
# AUTHENTICATION & JWT EXCEPTIONS
# =============================================================================

class TokenException(APIException):
    """
    Base exception for all token-related errors
    
    WHERE:
    - JWT authentication backend
    - Token verification functions
    - Token refresh endpoints
    
    WHEN:
    - Token validation fails
    - Token signature is invalid
    - Token is expired or blacklisted
    """
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "Token validation failed"
    default_code = "token_error"


class InvalidTokenException(TokenException):
    """
    Raised when token signature or structure is invalid
    
    EXAMPLE:
    - Malformed JWT
    - Wrong algorithm
    - Corrupted token
    """
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "Invalid or malformed token"
    default_code = "invalid_token"


class TokenExpiredException(TokenException):
    """
    Raised when token has expired
    
    EXAMPLE:
    - Access token expired after 15 minutes
    - Refresh token expired after 7 days
    """
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "Token has expired"
    default_code = "token_expired"


class TokenBlacklistedException(TokenException):
    """
    Raised when token is blacklisted (revoked)
    
    WHEN:
    - Token is blacklisted after logout
    - Token is marked as used (refresh token rotation)
    - Token is manually revoked
    
    EXAMPLE:
    - After logout, both access and refresh tokens are blacklisted
    - Old refresh token after rotation cannot be reused
    """
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "Token has been revoked - please login again"
    default_code = "token_blacklisted"


class TokenNotProvidedException(TokenException):
    """
    Raised when authentication requires a token but none provided
    
    WHEN:
    - Missing Authorization header
    - Empty Bearer token
    - Token required for endpoint
    """
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "Token is required for this action"
    default_code = "token_required"


class RefreshTokenRequiredException(TokenException):
    """
    Raised when refresh token is required but not provided
    
    WHEN:
    - Calling token refresh endpoint without refresh token
    - Attempting logout without refresh token
    """
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "Refresh token is required"
    default_code = "refresh_token_required"


class TokenAlreadyUsedException(TokenException):
    """
    Raised when attempting to reuse a refresh token
    
    WHEN:
    - Refresh token rotation detected
    - Same refresh token used twice
    
    WHY:
    - Indicates possible replay attack
    - Requires user to login again for security
    """
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "Refresh token already used or invalid - possible replay attack"
    default_code = "token_already_used"


class InvalidCredentialsException(APIException):
    """
    Raised when login credentials are invalid
    
    WHEN:
    - Wrong username/email
    - Wrong password
    - Account not found
    """
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "Invalid username or password"
    default_code = "invalid_credentials"


# =============================================================================
# AUTHORIZATION & PERMISSION EXCEPTIONS
# =============================================================================

class PermissionDeniedException(APIException):
    """
    Raised when user lacks required permissions
    
    WHEN:
    - User doesn't have admin role for admin endpoint
    - User trying to access other user's profile
    - Missing required permission for action
    """
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "You do not have permission to perform this action"
    default_code = "permission_denied"


class InsufficientPermissionsException(PermissionDeniedException):
    """
    Raised when user has insufficient permissions
    
    EXAMPLE:
    - Regular user trying to delete other users
    - User without verification trying to access restricted content
    """
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "Insufficient permissions for this action"
    default_code = "insufficient_permissions"


# =============================================================================
# ACCOUNT & USER EXCEPTIONS
# =============================================================================

class AccountDisabledException(APIException):
    """
    Raised when user account is disabled/suspended
    
    WHEN:
    - Account is flagged as inactive
    - Account is banned
    - Account is under review
    """
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "Your account has been disabled"
    default_code = "account_disabled"


class AccountNotVerifiedException(APIException):
    """
    Raised when account email verification is required
    
    WHEN:
    - User trying to login before email verification
    - Certain endpoints require verified email
    """
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "Please verify your email address"
    default_code = "account_not_verified"


class UserNotFound(APIException):
    """
    Raised when user doesn't exist in database
    
    WHEN:
    - Token contains user_id that doesn't exist
    - Accessing non-existent user profile
    - User deleted but token still valid
    """
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = "User not found"
    default_code = "user_not_found"


class ProfileNotFound(APIException):
    """
    Raised when user profile doesn't exist
    
    WHEN:
    - Accessing profile before creation
    - Profile is deleted
    """
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = "User profile not found"
    default_code = "profile_not_found"


class ProfileAlreadyExists(APIException):
    """
    Raised when attempting to create profile that already exists
    
    WHEN:
    - POST /profile/ when profile already exists
    - User trying to create second profile
    """
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "User profile already exists"
    default_code = "profile_already_exists"


class DuplicateUserException(APIException):
    """
    Raised when attempting to register with existing email/username
    
    WHEN:
    - Email already registered
    - Username already taken
    """
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "User with this email or username already exists"
    default_code = "duplicate_user"


# =============================================================================
# VALIDATION EXCEPTIONS
# =============================================================================

class ValidationFailedException(APIException):
    """
    Raised when data validation fails
    
    WHEN:
    - Serializer validation fails
    - Custom field validation fails
    - Business logic validation fails
    
    USAGE:
    - raise ValidationFailedException(detail="Email must be valid")
    """
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Validation failed"
    default_code = "validation_failed"

    def __init__(self, detail=None, code=None, errors=None):
        if detail is None:
            detail = self.default_detail
        if code is None:
            code = self.default_code
        
        self.detail = detail
        self.code = code
        self.errors = errors or {}
        
        super().__init__(detail=detail, code=code)


class InvalidEmailException(ValidationFailedException):
    """
    Raised when email format is invalid or email already exists
    """
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Invalid or already registered email address"
    default_code = "invalid_email"


class InvalidPasswordException(ValidationFailedException):
    """
    Raised when password doesn't meet requirements
    
    REQUIREMENTS:
    - Minimum 8 characters
    - At least one uppercase letter
    - At least one number
    - At least one special character
    """
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Password does not meet security requirements"
    default_code = "invalid_password"


class WeakPasswordException(InvalidPasswordException):
    """
    Raised when password is too weak
    """
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Password is too weak. Use a stronger password"
    default_code = "weak_password"


class PasswordMismatchException(ValidationFailedException):
    """
    Raised when password and confirm password don't match
    """
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Passwords do not match"
    default_code = "password_mismatch"


class InvalidPhoneException(ValidationFailedException):
    """
    Raised when phone number format is invalid
    """
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Invalid phone number format"
    default_code = "invalid_phone"


# =============================================================================
# RATE LIMITING & THROTTLING EXCEPTIONS
# =============================================================================

class RateLimitExceededException(APIException):
    """
    Raised when user exceeds rate limit
    
    WHEN:
    - Too many login attempts
    - Too many password reset requests
    - General endpoint rate limiting
    
    THROTTLE CLASSES:
    - ProfileRateThrottle (for profile endpoints)
    - AuthenticationRateThrottle (for auth endpoints)
    """
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    default_detail = "Rate limit exceeded. Please try again later"
    default_code = "rate_limit_exceeded"


class LoginAttemptExceededException(RateLimitExceededException):
    """
    Raised when too many failed login attempts
    
    SECURITY:
    - Prevents brute force attacks
    - Account may be temporarily locked
    """
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    default_detail = "Too many login attempts. Please try again later"
    default_code = "login_attempts_exceeded"


# =============================================================================
# EXTERNAL SERVICE & INFRASTRUCTURE EXCEPTIONS
# =============================================================================

class ExternalServiceException(APIException):
    """
    Raised when external service (email, payment, etc.) fails
    
    WHEN:
    - Email sending fails
    - Payment gateway unavailable
    - External API timeout
    """
    status_code = status.HTTP_502_BAD_GATEWAY
    default_detail = "External service unavailable"
    default_code = "external_service_error"


class EmailSendingException(ExternalServiceException):
    """
    Raised when email sending fails
    
    WHEN:
    - Verification email cannot be sent
    - Password reset email fails
    - Welcome email fails
    """
    status_code = status.HTTP_502_BAD_GATEWAY
    default_detail = "Failed to send email. Please try again later"
    default_code = "email_sending_failed"


class DatabaseException(APIException):
    """
    Raised when database operation fails
    
    WHEN:
    - Database connection lost
    - Transaction fails
    - Integrity constraint violation
    """
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_detail = "Database error occurred"
    default_code = "database_error"


# =============================================================================
# BUSINESS LOGIC EXCEPTIONS
# =============================================================================

class InvalidStateException(APIException):
    """
    Raised when action violates business logic state
    
    WHEN:
    - Cannot refresh token without valid refresh token
    - Cannot logout without active session
    - Cannot update profile before creation
    """
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Invalid operation for current state"
    default_code = "invalid_state"


class OperationNotAllowedException(APIException):
    """
    Raised when operation is not allowed
    
    WHEN:
    - Cannot delete own admin account
    - Cannot modify system users
    - Cannot perform action on own profile as admin
    """
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Operation not allowed"
    default_code = "operation_not_allowed"


# =============================================================================
# CUSTOM EXCEPTION HANDLER
# =============================================================================

def custom_exception_handler(exc, context):
    """
    Custom exception handler for DRF
    
    LOCATION:
    - Add to settings.py REST_FRAMEWORK['EXCEPTION_HANDLER']
    
    FEATURES:
    - Consistent response format
    - Automatic logging
    - Error code tracking
    - Request context preservation
    
    USAGE:
    REST_FRAMEWORK = {
        'EXCEPTION_HANDLER': 'common.exceptions.custom_exception_handler'
    }
    """
    from rest_framework.response import Response
    from rest_framework.views import exception_handler
    
    print(f"[EXC HANDLER] hit {exc.__class__.__name__}")
    # Call default exception handler first
    response = exception_handler(exc, context)
    
    # Log the exception
    if response is not None:
        logger.warning(
            f"API Exception: {exc.__class__.__name__} - {exc.detail}",
            extra={
                'exception_type': exc.__class__.__name__,
                'status_code': response.status_code,
                'user': context.get('request').user if context.get('request') else None,
                'path': context.get('request').path if context.get('request') else None,
                'method': context.get('request').method if context.get('request') else None,
            }
        )
        # Normalize DRF response into our standard error format
        from rest_framework.exceptions import APIException, ValidationError

        errors = None
        message = "An error occurred"
        error_code = None
        status_code = response.status_code

        if isinstance(exc, ValidationFailedException):
            message = str(exc.detail)
            error_code = getattr(exc, "code", None) or exc.default_code
            errors = exc.errors or response.data
        elif isinstance(exc, ValidationError):
            message = "Validation failed"
            error_code = "validation_failed"
            errors = response.data
        elif isinstance(exc, APIException):
            detail = exc.detail
            if isinstance(detail, (list, dict)):
                message = getattr(exc, "default_detail", message)
                errors = detail
            else:
                message = str(detail)
            error_code = getattr(exc, "default_code", None)

        response.data = {
            "success": False,
            "message": message,
            "error_code": error_code,
            "status_code": status_code,
        }
        if errors is not None:
            response.data["errors"] = errors
        print(f"[EXC HANDLER] response.data={response.data}")
    else:
        # Handle non-DRF exceptions
        logger.error(
            f"Unhandled Exception: {exc.__class__.__name__} - {str(exc)}",
            extra={
                'exception_type': exc.__class__.__name__,
                'user': context.get('request').user if context.get('request') else None,
                'path': context.get('request').path if context.get('request') else None,
            },
            exc_info=True
        )
        
        response = Response(
            {
                'success': False,
                'message': 'An unexpected error occurred',
                'error_code': 'server_error'
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    return response


# =============================================================================
# EXCEPTION MAPPING GUIDE
# =============================================================================
"""
USE THIS EXCEPTION MAPPING:

LOGIN/REGISTER:
- Invalid credentials → InvalidCredentialsException
- Account disabled → AccountDisabledException
- Email not verified → AccountNotVerifiedException
- Email already exists → DuplicateUserException

TOKEN OPERATIONS:
- Token missing → TokenNotProvidedException
- Token expired → TokenExpiredException
- Token invalid → InvalidTokenException
- Token blacklisted → TokenBlacklistedException
- Refresh token required → RefreshTokenRequiredException
- Refresh token already used → TokenAlreadyUsedException

PROFILE ENDPOINTS:
- Profile not found → ProfileNotFound
- Profile already exists → ProfileAlreadyExists
- User not found → UserNotFound
- Permission denied → PermissionDeniedException

VALIDATION:
- Invalid email → InvalidEmailException
- Invalid password → InvalidPasswordException
- Weak password → WeakPasswordException
- Password mismatch → PasswordMismatchException
- Any validation failure → ValidationFailedException(detail="Custom message")

RATE LIMITING:
- Rate limit exceeded → RateLimitExceededException
- Too many login attempts → LoginAttemptExceededException

EXTERNAL SERVICES:
- Email sending fails → EmailSendingException
- Database error → DatabaseException
- External API fails → ExternalServiceException

BUSINESS LOGIC:
- Invalid state → InvalidStateException
- Operation not allowed → OperationNotAllowedException
"""

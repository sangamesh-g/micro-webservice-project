"""
Common API response utilities for consistent response formatting

WHERE IT WORKS:
- Django REST Framework Views (APIView, ViewSets, Generic Views)
- Custom middleware for error handling
- Exception handlers in settings.py
- Serializer validation methods
- Signal handlers and background tasks
- Custom authentication backends
- Permission classes

WHEN IT WORKS:
- Request/Response cycle in DRF
- During view processing (GET, POST, PUT, DELETE, PATCH)
- Exception handling (try/catch blocks)
- Validation failures (serializer.is_valid() = False)
- Authentication failures (invalid tokens, wrong credentials)
- Authorization failures (permission denied)
- Database operation errors
- External API call failures
- File upload/download operations

HOW TO USE:
- Import: from common.responses import APIResponse, AuthResponse, ValidationResponse
- Replace manual Response() calls with these utilities
- Consistent JSON structure across all endpoints
- Automatic logging integration
- Standardized error codes for frontend handling

INTEGRATION POINTS:
- Views: Return these responses instead of manual Response objects
- Middleware: Use in process_exception() and process_response()
- Exception Handler: settings.REST_FRAMEWORK['EXCEPTION_HANDLER']
- Serializers: Return in custom validation methods
- Authentication: Use in JWT authentication backend failures
- Permissions: Use in permission_denied scenarios
"""

from rest_framework.response import Response
from rest_framework import status
from typing import Any, Dict, Optional
import logging

logger = logging.getLogger('common.responses')

class APIResponse:
    """
    Standardized API response class for consistent response formatting
    
    WHERE TO USE:
    - All DRF views (LoginView, RegisterView, etc.)
    - Custom middleware error handling
    - Exception handlers
    - Async task results
    - Webhook responses
    
    WHEN TO USE:
    - Successful operations (data retrieval, creation, updates)
    - Client errors (validation, authentication, permissions)
    - Server errors (database issues, external API failures)
    - Paginated data responses
    - Generic error scenarios
    
    REPLACES:
    - Manual Response(data, status=status.HTTP_200_OK)
    - Inconsistent error message formats
    - Ad-hoc response structures
    """
    
    @staticmethod
    def success(
        message: str = "Success", 
        data: Any = None, 
        status_code: int = status.HTTP_200_OK,
        meta: Optional[Dict] = None
    ) -> Response:
        """
        Create a successful response
        
        Args:
            message: Success message
            data: Response data
            status_code: HTTP status code
            meta: Additional metadata
            
        Returns:
            DRF Response object
        """
        response_data = {
            "success": True,
            "message": message,
        }
        
        if data is not None:
            response_data["data"] = data
            
        if meta:
            response_data["meta"] = meta
            
        logger.debug(f"Sending success response: {message}")
        return Response(response_data, status=status_code)
    
    @staticmethod
    def error(
        message: str = "An error occurred",
        errors: Any = None,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        error_code: Optional[str] = None
    ) -> Response:
        """
        Create an error response
        
        Args:
            message: Error message
            errors: Detailed error information
            status_code: HTTP status code
            error_code: Custom error code
            
        Returns:
            DRF Response object
        """
        response_data = {
            "success": False,
            "message": message,
        }
        
        if errors is not None:
            response_data["errors"] = errors
            
        if error_code:
            response_data["error_code"] = error_code
            
        logger.warning(f"Sending error response: {message} (status: {status_code})")
        return Response(response_data, status=status_code)
    
    @staticmethod
    def validation_error(
        message: str = "Validation failed",
        errors: Any = None
    ) -> Response:
        """
        Create a validation error response
        
        Args:
            message: Error message
            errors: Validation errors
            
        Returns:
            DRF Response object
        """
        return APIResponse.error(
            message=message,
            errors=errors,
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="VALIDATION_ERROR"
        )
    
    @staticmethod
    def authentication_error(
        message: str = "Authentication failed"
    ) -> Response:
        """
        Create an authentication error response
        
        Args:
            message: Error message
            
        Returns:
            DRF Response object
        """
        return APIResponse.error(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="AUTHENTICATION_ERROR"
        )
    
    @staticmethod
    def permission_error(
        message: str = "Permission denied"
    ) -> Response:
        """
        Create a permission error response
        
        Args:
            message: Error message
            
        Returns:
            DRF Response object
        """
        return APIResponse.error(
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="PERMISSION_ERROR"
        )
    
    @staticmethod
    def not_found_error(
        message: str = "Resource not found"
    ) -> Response:
        """
        Create a not found error response
        
        Args:
            message: Error message
            
        Returns:
            DRF Response object
        """
        return APIResponse.error(
            message=message,
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="NOT_FOUND"
        )
    
    @staticmethod
    def server_error(
        message: str = "Internal server error",
        error_details: Optional[str] = None
    ) -> Response:
        """
        Create a server error response
        
        Args:
            message: Error message
            error_details: Detailed error information (for logging)
            
        Returns:
            DRF Response object
        """
        if error_details:
            logger.error(f"Server error: {error_details}")
            
        return APIResponse.error(
            message=message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code="SERVER_ERROR"
        )
    
    @staticmethod
    def paginated_success(
        message: str = "Success",
        data: Any = None,
        page: int = 1,
        page_size: int = 10,
        total_count: int = 0,
        total_pages: int = 0
    ) -> Response:
        """
        Create a paginated success response
        
        Args:
            message: Success message
            data: Response data
            page: Current page number
            page_size: Number of items per page
            total_count: Total number of items
            total_pages: Total number of pages
            
        Returns:
            DRF Response object
        """
        meta = {
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total_count": total_count,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_previous": page > 1
            }
        }
        
        return APIResponse.success(
            message=message,
            data=data,
            meta=meta
        )


class AuthResponse:
    """
    Authentication-specific response utilities
    
    WHERE TO USE:
    - LoginView POST method
    - RegisterView POST method  
    - RefreshTokenView POST method
    - LogoutView POST method
    - JWT authentication backend
    - Custom authentication middleware
    - Password reset flows
    
    WHEN TO USE:
    - User successfully logs in
    - User successfully registers
    - Token refresh operations
    - User logout operations
    - Authentication failures (wrong password, disabled account)
    - Token validation failures (expired, invalid, blacklisted)
    - Authorization failures
    
    SCENARIOS:
    - POST /auth/login/ → login_success() or invalid_credentials()
    - POST /auth/register/ → registration_success() or email_already_exists()
    - POST /auth/refresh/ → token_refresh_success() or token_invalid()
    - POST /auth/logout/ → logout_success()
    - JWT middleware → token_blacklisted() or account_disabled()
    """
    
    @staticmethod
    def login_success(tokens: Dict, user_data: Dict) -> Response:
        """
        Create a successful login response
        
        Args:
            tokens: Access and refresh tokens
            user_data: User information
            
        Returns:
            DRF Response object
        """
        return APIResponse.success(
            message="Login successful",
            data={
                "tokens": tokens,
                "user": user_data
            },
            status_code=status.HTTP_200_OK
        )
    
    @staticmethod
    def registration_success(tokens: Dict, user_data: Dict) -> Response:
        """
        Create a successful registration response
        
        Args:
            tokens: Access and refresh tokens
            user_data: User information
            
        Returns:
            DRF Response object
        """
        return APIResponse.success(
            message="Registration successful",
            data={
                "tokens": tokens,
                "user": user_data
            },
            status_code=status.HTTP_201_CREATED
        )
    
    @staticmethod
    def token_refresh_success(tokens: Dict) -> Response:
        """
        Create a successful token refresh response
        
        Args:
            tokens: New access and refresh tokens
            
        Returns:
            DRF Response object
        """
        return APIResponse.success(
            message="Tokens refreshed successfully",
            data={"tokens": tokens}
        )
    
    @staticmethod
    def logout_success(message: str = "Logout successful") -> Response:
        """
        Create a successful logout response
        
        Args:
            message: Success message
            
        Returns:
            DRF Response object
        """
        return APIResponse.success(
            message=message,
            status_code=status.HTTP_200_OK
        )
    
    @staticmethod
    def invalid_credentials() -> Response:
        """
        Create an invalid credentials response
        
        Returns:
            DRF Response object
        """
        return APIResponse.authentication_error(
            message="Invalid email or password"
        )
    
    @staticmethod
    def account_disabled() -> Response:
        """
        Create an account disabled response
        
        Returns:
            DRF Response object
        """
        return APIResponse.authentication_error(
            message="User account is disabled"
        )
    
    @staticmethod
    def token_invalid() -> Response:
        """
        Create an invalid token response
        
        Returns:
            DRF Response object
        """
        return APIResponse.authentication_error(
            message="Invalid or expired token"
        )
    
    @staticmethod
    def token_blacklisted() -> Response:
        """
        Create a blacklisted token response
        
        Returns:
            DRF Response object
        """
        return APIResponse.authentication_error(
            message="Token has been revoked"
        )
    
    @staticmethod
    def token_required() -> Response:
        """
        Create a token required response
        
        Returns:
            DRF Response object
        """
        return APIResponse.authentication_error(
            message="Refresh token is required"
        )


class ProfileResponse:
    """
    Profile-specific response utilities
    
    WHERE TO USE:
    - UserProfileView GET/POST/PUT methods
    - Profile serializer validation
    - Profile signal handlers
    - Profile service layer methods
    
    WHEN TO USE:
    - User successfully retrieves profile
    - User successfully creates profile
    - User successfully updates profile
    - Profile not found (404)
    - Profile already exists (400)
    - Profile update validation failures
    
    SCENARIOS:
    - GET /profile/ → profile_retrieval_success()
    - POST /profile/ → profile_creation_success()
    - PUT /profile/ → profile_update_success()
    - Profile doesn't exist → profile_not_found()
    - Profile already exists → profile_already_exists()
    """
    
    @staticmethod
    def profile_retrieval_success(profile_data: Dict) -> Response:
        """
        Create a successful profile retrieval response
        
        WHERE: GET /api/profile/
        WHEN: User retrieves their profile
        
        Args:
            profile_data: Serialized profile data
            
        Returns:
            DRF Response object
        """
        return APIResponse.success(
            message="Profile retrieved successfully",
            data=profile_data,
            status_code=status.HTTP_200_OK
        )
    
    @staticmethod
    def profile_creation_success(profile_data: Dict) -> Response:
        """
        Create a successful profile creation response
        
        WHERE: POST /api/profile/
        WHEN: User creates their profile for the first time
        
        Args:
            profile_data: Serialized profile data
            
        Returns:
            DRF Response object
        """
        return APIResponse.success(
            message="Profile created successfully",
            data=profile_data,
            status_code=status.HTTP_201_CREATED
        )
    
    @staticmethod
    def profile_update_success(profile_data: Dict) -> Response:
        """
        Create a successful profile update response
        
        WHERE: PUT /api/profile/
        WHEN: User updates their existing profile
        
        Args:
            profile_data: Updated serialized profile data
            
        Returns:
            DRF Response object
        """
        return APIResponse.success(
            message="Profile updated successfully!!sangu",
            data=profile_data,
            status_code=status.HTTP_200_OK
        )
    
    @staticmethod
    def profile_not_found() -> Response:
        """
        Create a profile not found response
        
        WHERE: GET /api/profile/ when profile doesn't exist
        WHEN: User has no profile yet
        
        Returns:
            DRF Response object
        """
        return APIResponse.not_found_error(
            message="Profile not found. Create a profile first."
        )
    
    @staticmethod
    def profile_already_exists() -> Response:
        """
        Create a profile already exists response
        
        WHERE: POST /api/profile/ when trying to create duplicate
        WHEN: User tries to create profile but one already exists
        
        Returns:
            DRF Response object
        """
        return APIResponse.validation_error(
            message="Profile already exists. Use PUT to update.",
            errors={"profile": ["A profile already exists for this user"]}
        )


class ValidationResponse:
    """
    Validation-specific response utilities
    
    WHERE TO USE:
    - Serializer validation methods
    - Form validation in views
    - Custom field validators
    - Model clean() methods
    - Pre-save signal handlers
    
    WHEN TO USE:
    - Registration form validation failures
    - Profile update validation errors
    - Password validation failures
    - Email format/uniqueness validation
    - Required field validation
    - Custom business rule validation
    
    SCENARIOS:
    - User tries to register with existing email → email_already_exists()
    - Password and confirm password don't match → password_mismatch()
    - Password doesn't meet complexity requirements → weak_password()
    - Required field is missing → required_field()
    - Custom validation fails in serializer.validate()
    
    INTEGRATION:
    - if serializer.is_valid(): → process data
    - else: → return ValidationResponse.validation_error()
    """
    
    @staticmethod
    def email_already_exists() -> Response:
        """
        Create an email already exists response
        
        Returns:
            DRF Response object
        """
        return APIResponse.validation_error(
            message="An account with this email already exists",
            errors={"email": ["This email is already registered"]}
        )
    
    @staticmethod
    def password_mismatch() -> Response:
        """
        Create a password mismatch response
        
        Returns:
            DRF Response object
        """
        return APIResponse.validation_error(
            message="Passwords do not match",
            errors={"password_confirm": ["Password confirmation does not match password"]}
        )
    
    @staticmethod
    def weak_password(errors: list) -> Response:
        """
        Create a weak password response
        
        Args:
            errors: List of password validation errors
            
        Returns:
            DRF Response object
        """
        return APIResponse.validation_error(
            message="Password does not meet requirements",
            errors={"password": errors}
        )
    
    @staticmethod
    def required_field(field_name: str) -> Response:
        """
        Create a required field response
        
        Args:
            field_name: Name of the required field
            
        Returns:
            DRF Response object
        """
        return APIResponse.validation_error(
            message=f"{field_name} is required",
            errors={field_name: ["This field is required"]}
        )


def handle_exception_response(exception: Exception, context: str = "") -> Response:
    """
    Handle unexpected exceptions and return appropriate response
    
    WHERE TO USE:
    - View try/catch blocks
    - Custom exception middleware
    - DRF exception handlers
    - Signal handlers
    - Async task error handling
    - External API integration error handling
    
    WHEN TO USE:
    - Database connection failures
    - External API timeouts
    - Unexpected validation errors
    - File system errors
    - Memory/resource exhaustion
    - Third-party library exceptions
    - Programming errors (unexpected None values, etc.)
    
    USAGE PATTERN:
    try:
        # risky operation
        result = some_operation()
        return APIResponse.success(data=result)
    except Exception as e:
        return handle_exception_response(e, "user_registration")
    
    Args:
        exception: The exception that occurred
        context: Additional context about where the exception occurred
        
    Returns:
        DRF Response object
    """
    error_message = str(exception)
    
    # Log the full exception details
    logger.error(
        f"Unexpected exception in {context}: {exception.__class__.__name__}: {error_message}",
        exc_info=True
    )
    
    # Return a generic server error response
    return APIResponse.server_error(
        message="An unexpected error occurred",
        error_details=f"{context}: {error_message}" if context else error_message
    )
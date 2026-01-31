"""
Common API response utilities for consistent response formatting
"""

from rest_framework.response import Response
from rest_framework import status
from typing import Any, Dict, Optional, Union
import logging

logger = logging.getLogger('apps.users')

class APIResponse:
    """
    Standardized API response class for consistent response formatting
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


class ValidationResponse:
    """
    Validation-specific response utilities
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
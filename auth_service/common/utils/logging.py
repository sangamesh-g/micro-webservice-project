"""
Logging Utility Functions

Helper functions to make logging easier throughout the application.
Provides structured logging for common events like authentication, errors, etc.
"""

import logging
from typing import Any, Dict, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from django.contrib.auth import get_user_model
    User = get_user_model()
else:
    User = 'User'  # String fallback for runtime


def get_logger(module_name: str) -> logging.Logger:
    """
    Get a logger for a specific module.
    
    Usage:
        from common.utils.logging import get_logger
        logger = get_logger(__name__)
        logger.info("Something happened")
    
    Args:
        module_name: Usually __name__ of the calling module
        
    Returns:
        Logger instance configured for the module
    """
    return logging.getLogger(module_name)


def log_authentication_success(
    user: User,
    request_ip: str,
    extra_info: Optional[Dict[str, Any]] = None
):
    """
    Log successful authentication events.
    
    Args:
        user: Authenticated user object
        request_ip: IP address of the request
        extra_info: Additional context to log
    """
    logger = logging.getLogger('apps.users.authentication')
    
    message = (
        f"Authentication success | "
        f"user_id={user.id} | "
        f"username={user.username} | "
        f"email={user.email} | "
        f"ip={request_ip}"
    )
    
    if extra_info:
        message += f" | extra={extra_info}"
    
    logger.info(message)


def log_authentication_failure(
    identifier: str,
    reason: str,
    request_ip: str,
    extra_info: Optional[Dict[str, Any]] = None
):
    """
    Log failed authentication attempts.
    
    Args:
        identifier: Username, email, or other identifier used
        reason: Reason for failure (e.g., "invalid_credentials", "account_locked")
        request_ip: IP address of the request
        extra_info: Additional context to log
    """
    logger = logging.getLogger('apps.users.authentication')
    
    message = (
        f"Authentication failed | "
        f"identifier={identifier} | "
        f"reason={reason} | "
        f"ip={request_ip}"
    )
    
    if extra_info:
        message += f" | extra={extra_info}"
    
    logger.warning(message)


def log_token_generation(
    user: User,
    token_type: str,
    request_ip: str
):
    """
    Log token generation events.
    
    Args:
        user: User for whom token was generated
        token_type: Type of token (e.g., "access", "refresh")
        request_ip: IP address of the request
    """
    logger = logging.getLogger('apps.users.authentication')
    
    logger.info(
        f"Token generated | "
        f"user_id={user.id} | "
        f"username={user.username} | "
        f"token_type={token_type} | "
        f"ip={request_ip}"
    )


def log_token_refresh(
    user: User,
    request_ip: str
):
    """
    Log token refresh events.
    
    Args:
        user: User refreshing token
        request_ip: IP address of the request
    """
    logger = logging.getLogger('apps.users.authentication')
    
    logger.info(
        f"Token refreshed | "
        f"user_id={user.id} | "
        f"username={user.username} | "
        f"ip={request_ip}"
    )


def log_user_logout(
    user: User,
    request_ip: str
):
    """
    Log logout events.
    
    Args:
        user: User logging out
        request_ip: IP address of the request
    """
    logger = logging.getLogger('apps.users.authentication')
    
    logger.info(
        f"User logout | "
        f"user_id={user.id} | "
        f"username={user.username} | "
        f"ip={request_ip}"
    )


def log_user_registration(
    user: User,
    request_ip: str
):
    """
    Log user registration events.
    
    Args:
        user: Newly registered user
        request_ip: IP address of the request
    """
    logger = logging.getLogger('apps.users')
    
    logger.info(
        f"User registered | "
        f"user_id={user.id} | "
        f"username={user.username} | "
        f"email={user.email} | "
        f"ip={request_ip}"
    )


def log_profile_update(
    user: User,
    updated_fields: list,
    request_ip: str
):
    """
    Log profile update events.
    
    Args:
        user: User whose profile was updated
        updated_fields: List of fields that were updated
        request_ip: IP address of the request
    """
    logger = logging.getLogger('apps.users')
    
    logger.info(
        f"Profile updated | "
        f"user_id={user.id} | "
        f"username={user.username} | "
        f"fields={','.join(updated_fields)} | "
        f"ip={request_ip}"
    )


def log_security_event(
    event_type: str,
    description: str,
    severity: str = "WARNING",
    user: Optional[User] = None,
    request_ip: Optional[str] = None,
    extra_info: Optional[Dict[str, Any]] = None
):
    """
    Log security-related events.
    
    Args:
        event_type: Type of security event (e.g., "suspicious_activity", "rate_limit")
        description: Description of the event
        severity: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        user: User involved (if applicable)
        request_ip: IP address (if applicable)
        extra_info: Additional context
    """
    logger = logging.getLogger('django.security')
    
    message = f"Security event | type={event_type} | description={description}"
    
    if user:
        message += f" | user_id={user.id} | username={user.username}"
    
    if request_ip:
        message += f" | ip={request_ip}"
    
    if extra_info:
        message += f" | extra={extra_info}"
    
    # Get the appropriate log level
    log_level = getattr(logging, severity.upper(), logging.WARNING)
    logger.log(log_level, message)


def log_business_logic_error(
    module: str,
    operation: str,
    error: Exception,
    user: Optional[User] = None,
    extra_context: Optional[Dict[str, Any]] = None
):
    """
    Log business logic errors with context.
    
    Args:
        module: Module where error occurred
        operation: Operation being performed
        error: Exception that was raised
        user: User involved (if applicable)
        extra_context: Additional context information
    """
    logger = logging.getLogger(module)
    
    message = (
        f"Business logic error | "
        f"operation={operation} | "
        f"error={error.__class__.__name__}: {str(error)}"
    )
    
    if user:
        message += f" | user_id={user.id}"
    
    if extra_context:
        message += f" | context={extra_context}"
    
    logger.error(message, exc_info=True)


def log_api_call(
    service_name: str,
    endpoint: str,
    method: str,
    status_code: int,
    response_time_ms: float,
    success: bool = True
):
    """
    Log external API calls.
    
    Args:
        service_name: Name of external service
        endpoint: API endpoint called
        method: HTTP method
        status_code: Response status code
        response_time_ms: Time taken in milliseconds
        success: Whether call was successful
    """
    logger = logging.getLogger('apps.users.services')
    
    message = (
        f"External API call | "
        f"service={service_name} | "
        f"endpoint={endpoint} | "
        f"method={method} | "
        f"status={status_code} | "
        f"time={response_time_ms}ms | "
        f"success={success}"
    )
    
    if success:
        logger.info(message)
    else:
        logger.warning(message)


def log_database_operation(
    operation: str,
    model_name: str,
    record_id: Optional[Any] = None,
    success: bool = True,
    error: Optional[Exception] = None
):
    """
    Log database operations for auditing.
    
    Args:
        operation: Type of operation (CREATE, UPDATE, DELETE)
        model_name: Name of the model
        record_id: ID of the record (if applicable)
        success: Whether operation succeeded
        error: Exception if operation failed
    """
    logger = logging.getLogger('apps.users.services')
    
    message = (
        f"Database operation | "
        f"operation={operation} | "
        f"model={model_name}"
    )
    
    if record_id:
        message += f" | id={record_id}"
    
    message += f" | success={success}"
    
    if error:
        message += f" | error={error.__class__.__name__}: {str(error)}"
        logger.error(message, exc_info=True)
    else:
        logger.info(message)


def get_client_ip(request) -> str:
    """
    Extract client IP from request.
    
    Args:
        request: Django request object
        
    Returns:
        Client IP address as string
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR', 'unknown')
    return ip

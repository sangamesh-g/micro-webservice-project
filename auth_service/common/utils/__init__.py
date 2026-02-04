"""
Common utilities package initialization
"""

# Make logging utilities easily importable
from .logging import (
    get_logger,
    log_authentication_success,
    log_authentication_failure,
    log_token_generation,
    log_token_refresh,
    log_user_logout,
    log_user_registration,
    log_profile_update,
    log_security_event,
    log_business_logic_error,
    log_api_call,
    log_database_operation,
    get_client_ip,
)

__all__ = [
    'get_logger',
    'log_authentication_success',
    'log_authentication_failure',
    'log_token_generation',
    'log_token_refresh',
    'log_user_logout',
    'log_user_registration',
    'log_profile_update',
    'log_security_event',
    'log_business_logic_error',
    'log_api_call',
    'log_database_operation',
    'get_client_ip',
]

"""
Request Logging Middleware

Logs incoming requests and outgoing responses with details like:
- HTTP method, path, status code
- User information
- Response time
- Request/response body (for debugging)
"""

import logging
import time
import json
from django.utils.deprecation import MiddlewareMixin

# Get logger for middleware
logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(MiddlewareMixin):
    """
    Middleware to log all HTTP requests and responses.
    
    Logs:
    - Request: method, path, user, IP address
    - Response: status code, processing time
    - Errors: detailed information for failed requests
    """

    def process_request(self, request):
        """
        Called on each request before the view is called.
        Store start time for performance measurement.
        """
        # Store request start time
        request._start_time = time.time()
        
        # Get user info
        user = getattr(request, 'user', None)
        user_info = 'anonymous'
        
        if user and user.is_authenticated:
            user_info = f"user_id={user.id}, username={user.username}"
        
        # Get client IP
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', 'unknown')
        
        # Log incoming request
        logger.info(
            f"REQUEST | {request.method} {request.path} | "
            f"IP: {ip} | User: {user_info}"
        )
        
        # Optional: Log request body for debugging (be careful with sensitive data)
        if request.method in ['POST', 'PUT', 'PATCH'] and request.body:
            try:
                # Attempt to parse JSON body
                body = json.loads(request.body)
                
                # Redact sensitive fields
                sensitive_fields = ['password', 'token', 'secret', 'api_key']
                for field in sensitive_fields:
                    if field in body:
                        body[field] = '***REDACTED***'
                
                logger.debug(f"REQUEST BODY | {request.path} | {json.dumps(body)}")
            except (json.JSONDecodeError, UnicodeDecodeError):
                # Not JSON or can't decode
                logger.debug(f"REQUEST BODY | {request.path} | [non-JSON data]")

    def process_response(self, request, response):
        """
        Called on each response after the view is called.
        Log response details and processing time.
        """
        # Calculate processing time
        if hasattr(request, '_start_time'):
            processing_time = time.time() - request._start_time
            processing_time_ms = round(processing_time * 1000, 2)
        else:
            processing_time_ms = 0
        
        # Get user info
        user = getattr(request, 'user', None)
        user_info = 'anonymous'
        
        if user and user.is_authenticated:
            user_info = f"user_id={user.id}"
        
        # Log response
        status_code = response.status_code
        
        # Choose log level based on status code
        if status_code >= 500:
            log_level = logging.ERROR
        elif status_code >= 400:
            log_level = logging.WARNING
        else:
            log_level = logging.INFO
        
        logger.log(
            log_level,
            f"RESPONSE | {request.method} {request.path} | "
            f"Status: {status_code} | "
            f"Time: {processing_time_ms}ms | "
            f"User: {user_info}"
        )
        
        # Optional: Log response body for debugging
        if status_code >= 400:
            try:
                # Try to extract response content
                if hasattr(response, 'data'):
                    # DRF Response
                    logger.debug(
                        f"RESPONSE BODY | {request.path} | {json.dumps(response.data)}"
                    )
                elif hasattr(response, 'content'):
                    # Django HttpResponse
                    content = response.content.decode('utf-8')[:500]  # Limit to 500 chars
                    logger.debug(f"RESPONSE BODY | {request.path} | {content}")
            except Exception as e:
                logger.debug(f"Could not log response body: {e}")
        
        return response

    def process_exception(self, request, exception):
        """
        Called when a view raises an exception.
        Log the error with full details.
        """
        # Get user info
        user = getattr(request, 'user', None)
        user_info = 'anonymous'
        
        if user and user.is_authenticated:
            user_info = f"user_id={user.id}, username={user.username}"
        
        # Log the exception
        logger.error(
            f"EXCEPTION | {request.method} {request.path} | "
            f"User: {user_info} | "
            f"Error: {exception.__class__.__name__}: {str(exception)}",
            exc_info=True  # Include full traceback
        )

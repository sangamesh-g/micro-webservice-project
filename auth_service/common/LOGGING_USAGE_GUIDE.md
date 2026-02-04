# Logging Usage Guide

This guide shows you how to use the logging system in the auth_service project.

## Quick Start

### 1. Basic Logging in Views

```python
from common.utils.logging import get_logger

logger = get_logger(__name__)

class MyView(APIView):
    def get(self, request):
        logger.info("MyView GET request received")
        
        try:
            # Your logic here
            result = some_operation()
            logger.debug(f"Operation result: {result}")
            return Response({"data": result})
        except Exception as e:
            logger.error(f"Error in MyView: {e}", exc_info=True)
            raise
```

### 2. Authentication Logging

```python
from common.utils.logging import (
    log_authentication_success,
    log_authentication_failure,
    log_token_generation,
    get_client_ip
)

# In your login view
class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.validated_data['user']
        
        # Log successful authentication
        log_authentication_success(
            user=user,
            request_ip=get_client_ip(request)
        )
        
        # Generate tokens
        tokens = generate_tokens(user)
        
        # Log token generation
        log_token_generation(
            user=user,
            token_type='access',
            request_ip=get_client_ip(request)
        )
        
        return Response(tokens)

# For failed login attempts
def authenticate_user(username, password, request_ip):
    user = User.objects.filter(username=username).first()
    
    if not user or not user.check_password(password):
        log_authentication_failure(
            identifier=username,
            reason='invalid_credentials',
            request_ip=request_ip
        )
        raise AuthenticationFailed("Invalid credentials")
    
    return user
```

### 3. User Registration Logging

```python
from common.utils.logging import log_user_registration, get_client_ip

class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.save()
        
        # Log registration
        log_user_registration(
            user=user,
            request_ip=get_client_ip(request)
        )
        
        return Response({"message": "User registered successfully"})
```

### 4. Profile Update Logging

```python
from common.utils.logging import log_profile_update, get_client_ip

class ProfileUpdateView(APIView):
    def patch(self, request):
        user = request.user
        serializer = ProfileSerializer(user.profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        
        # Track which fields were updated
        updated_fields = list(serializer.validated_data.keys())
        
        serializer.save()
        
        # Log profile update
        log_profile_update(
            user=user,
            updated_fields=updated_fields,
            request_ip=get_client_ip(request)
        )
        
        return Response(serializer.data)
```

### 5. Security Event Logging

```python
from common.utils.logging import log_security_event, get_client_ip

# Example: Rate limiting
class SomeView(APIView):
    def post(self, request):
        if is_rate_limited(request):
            log_security_event(
                event_type='rate_limit_exceeded',
                description=f'Rate limit exceeded for endpoint {request.path}',
                severity='WARNING',
                user=request.user if request.user.is_authenticated else None,
                request_ip=get_client_ip(request)
            )
            raise Throttled("Too many requests")
        
        # Process request...

# Example: Suspicious activity
def detect_suspicious_activity(request):
    if is_suspicious(request):
        log_security_event(
            event_type='suspicious_activity',
            description='Multiple failed login attempts detected',
            severity='ERROR',
            request_ip=get_client_ip(request),
            extra_info={'attempts': 5, 'timeframe': '5 minutes'}
        )
```

### 6. Business Logic Error Logging

```python
from common.utils.logging import log_business_logic_error

def create_user_profile(user, data):
    try:
        profile = Profile.objects.create(user=user, **data)
        return profile
    except Exception as e:
        log_business_logic_error(
            module='apps.users.services',
            operation='create_user_profile',
            error=e,
            user=user,
            extra_context={'data': data}
        )
        raise
```

### 7. Database Operation Logging

```python
from common.utils.logging import log_database_operation

def update_user_role(user_id, new_role):
    try:
        user = User.objects.get(id=user_id)
        user.role = new_role
        user.save()
        
        log_database_operation(
            operation='UPDATE',
            model_name='User',
            record_id=user_id,
            success=True
        )
        
        return user
    except Exception as e:
        log_database_operation(
            operation='UPDATE',
            model_name='User',
            record_id=user_id,
            success=False,
            error=e
        )
        raise
```

### 8. External API Call Logging

```python
from common.utils.logging import log_api_call
import time

def call_external_service(endpoint, method='GET'):
    start_time = time.time()
    
    try:
        response = requests.request(method, endpoint)
        response_time = (time.time() - start_time) * 1000  # Convert to ms
        
        log_api_call(
            service_name='external_service',
            endpoint=endpoint,
            method=method,
            status_code=response.status_code,
            response_time_ms=response_time,
            success=response.status_code < 400
        )
        
        return response
    except Exception as e:
        response_time = (time.time() - start_time) * 1000
        
        log_api_call(
            service_name='external_service',
            endpoint=endpoint,
            method=method,
            status_code=0,
            response_time_ms=response_time,
            success=False
        )
        raise
```

## Log Files

The logging system creates the following log files in `auth_service/logs/`:

1. **auth_service.log** - General application logs (DEBUG level)
   - All application events
   - Detailed for debugging

2. **authentication.log** - Authentication events (INFO level, JSON format)
   - Login/logout
   - Token generation/refresh
   - Registration

3. **security.log** - Security events (WARNING level, JSON format)
   - Failed authentication attempts
   - Rate limiting
   - Suspicious activity
   - CSRF issues

4. **errors.log** - Error logs only (ERROR level)
   - Exceptions
   - Crashes
   - Critical failures

## Log Rotation

All log files automatically rotate:
- **Max file size**: 5-10 MB (depending on file type)
- **Backup count**: 3-10 files kept
- Old files are automatically deleted

## Console Output

During development, logs also appear in the console with INFO level and above.

## Log Levels

Use appropriate log levels:

```python
logger.debug("Detailed debugging information")    # Development only
logger.info("General informational message")      # Normal operations
logger.warning("Warning message")                 # Something unexpected
logger.error("Error message")                     # Something failed
logger.critical("Critical message")               # System-level failure
```

## Best Practices

1. **Include context**: Always log user ID, IP, and relevant identifiers
2. **Redact sensitive data**: Never log passwords, tokens, or API keys
3. **Use structured logging**: Include key=value pairs for easy parsing
4. **Log at appropriate levels**: Don't spam INFO with DEBUG-level details
5. **Include exception info**: Use `exc_info=True` for errors
6. **Be concise**: Keep log messages short and meaningful

## Middleware Logging

The `RequestLoggingMiddleware` automatically logs:
- All incoming requests (method, path, IP, user)
- All responses (status code, processing time)
- All exceptions (with full traceback)

You don't need to manually log requests/responses in your views.

## Example: Complete View with Logging

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from common.utils.logging import (
    get_logger,
    log_authentication_success,
    get_client_ip
)

logger = get_logger(__name__)

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get user profile - automatically logged by middleware"""
        logger.debug(f"Fetching profile for user {request.user.id}")
        
        try:
            profile = request.user.profile
            serializer = ProfileSerializer(profile)
            
            logger.info(f"Profile retrieved successfully for user {request.user.id}")
            return Response(serializer.data)
            
        except Exception as e:
            logger.error(
                f"Error fetching profile for user {request.user.id}: {e}",
                exc_info=True
            )
            raise
    
    def patch(self, request):
        """Update user profile"""
        logger.info(f"Profile update requested by user {request.user.id}")
        
        try:
            profile = request.user.profile
            serializer = ProfileSerializer(profile, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            
            # Track updated fields
            updated_fields = list(serializer.validated_data.keys())
            
            serializer.save()
            
            # Log the update
            from common.utils.logging import log_profile_update
            log_profile_update(
                user=request.user,
                updated_fields=updated_fields,
                request_ip=get_client_ip(request)
            )
            
            logger.info(
                f"Profile updated successfully for user {request.user.id}, "
                f"fields: {', '.join(updated_fields)}"
            )
            
            return Response(serializer.data)
            
        except Exception as e:
            logger.error(
                f"Error updating profile for user {request.user.id}: {e}",
                exc_info=True
            )
            raise
```

## Viewing Logs

### During Development (Console)
Logs appear in your terminal where the Django server is running.

### In Production
Access log files directly:
```bash
# View real-time logs
tail -f auth_service/logs/auth_service.log

# View errors only
tail -f auth_service/logs/errors.log

# View authentication events
tail -f auth_service/logs/authentication.log

# Search for specific user
grep "user_id=123" auth_service/logs/auth_service.log
```

## Troubleshooting

### Logs not appearing?
1. Check that `LOGS_DIR` exists (should be auto-created)
2. Check file permissions
3. Verify logging configuration in settings
4. Check that middleware is enabled

### Too many logs?
1. Increase log level in settings (INFO → WARNING)
2. Adjust handler levels
3. Disable DEBUG logs in production

### Want JSON logs everywhere?
Change formatters in settings to use 'json' instead of 'verbose' or 'simple'.

# Logging System - Complete Reference

## Overview

The logging system for auth_service is fully configured and ready to use. It provides comprehensive logging capabilities for authentication, security, errors, and general application events.

## Architecture

### Components

1. **Django Logging Configuration** (`settings/base.py`)
   - Formatters (verbose, simple, JSON)
   - Handlers (console, file handlers for different log types)
   - Loggers (Django, apps, security)

2. **Request Logging Middleware** (`common/middleware/logging.py`)
   - Automatically logs all HTTP requests and responses
   - Captures request method, path, user, IP, status code, processing time
   - Logs exceptions with full tracebacks

3. **Logging Utilities** (`common/utils/logging.py`)
   - Helper functions for common logging scenarios
   - Structured logging with consistent format
   - Functions for auth, security, business logic, API calls, etc.

## Log Files

All logs are stored in: `auth_service/logs/`

| File | Purpose | Format | Level | Rotation |
|------|---------|--------|-------|----------|
| `auth_service.log` | General application logs | Verbose | DEBUG | 10MB / 5 backups |
| `authentication.log` | Auth events (login, logout, tokens) | JSON | INFO | 5MB / 3 backups |
| `security.log` | Security events (suspicious activity) | JSON | WARNING | 5MB / 5 backups |
| `errors.log` | Errors and exceptions only | Verbose | ERROR | 10MB / 10 backups |

## Configuration Details

### Formatters

**Verbose Format:**
```
{levelname} {asctime} {module} {process:d} {thread:d} {message}
Example: ERROR 2026-02-04 views 12345 14032 Database connection failed
```

**Simple Format:**
```
{levelname} {asctime} {message}
Example: INFO 2026-02-04 User logged in
```

**JSON Format:**
```json
{"level": "ERROR", "time": "2026-02-04", "module": "views", "message": "Database failed"}
```

### Handlers

**Console Handler:**
- Outputs to terminal/stdout
- Simple format
- INFO level and above
- Active during development

**File Handlers:**
- Rotating file handlers (auto-rotate when size limit reached)
- Different handlers for different log types
- Automatic backup and cleanup

### Loggers

**Django Core Loggers:**
- `django` - General Django events (INFO+)
- `django.request` - Unhandled exceptions, 500 errors (ERROR+)
- `django.security` - CSRF, security events (WARNING+)

**Application Loggers:**
- `apps.users` - User-related events (DEBUG+)
- `apps.users.authentication` - Auth-specific events (INFO+)
- `apps.users.views` - View layer logs (INFO+)
- `apps.users.services` - Business logic logs (INFO+)
- `common.authentication` - Shared auth utilities (INFO+)

## Usage Examples

### Basic Logging

```python
from common.utils.logging import get_logger

logger = get_logger(__name__)

logger.debug("Detailed debug info")
logger.info("Something happened")
logger.warning("Warning message")
logger.error("Error occurred", exc_info=True)
logger.critical("Critical system failure")
```

### Authentication Events

```python
from common.utils.logging import (
    log_authentication_success,
    log_authentication_failure,
    log_token_generation,
    get_client_ip
)

# Successful login
log_authentication_success(
    user=user,
    request_ip=get_client_ip(request)
)

# Failed login
log_authentication_failure(
    identifier='john@example.com',
    reason='invalid_password',
    request_ip=get_client_ip(request)
)

# Token generation
log_token_generation(
    user=user,
    token_type='access',
    request_ip=get_client_ip(request)
)
```

### Security Events

```python
from common.utils.logging import log_security_event

log_security_event(
    event_type='rate_limit_exceeded',
    description='Too many login attempts',
    severity='WARNING',
    user=request.user,
    request_ip=get_client_ip(request),
    extra_info={'attempts': 5}
)
```

### Business Logic Errors

```python
from common.utils.logging import log_business_logic_error

try:
    result = perform_operation()
except Exception as e:
    log_business_logic_error(
        module='apps.users.services',
        operation='perform_operation',
        error=e,
        user=request.user,
        extra_context={'param': 'value'}
    )
    raise
```

## Automatic Request/Response Logging

The `RequestLoggingMiddleware` automatically logs:

**Request Logging:**
```
INFO REQUEST | GET /api/users/ | IP: 127.0.0.1 | User: user_id=1, username=john
```

**Response Logging:**
```
INFO RESPONSE | GET /api/users/ | Status: 200 | Time: 45.32ms | User: user_id=1
```

**Error Logging:**
```
ERROR EXCEPTION | POST /api/login/ | User: anonymous | Error: ValidationError: Invalid credentials
```

## Best Practices

### 1. Log Levels
- **DEBUG**: Detailed diagnostic info (development only)
- **INFO**: General informational messages (normal operations)
- **WARNING**: Something unexpected but not critical
- **ERROR**: Error that prevented an operation
- **CRITICAL**: Serious system-level failure

### 2. Include Context
Always include relevant context:
```python
logger.info(f"User {user.id} performed action X on resource {resource.id}")
```

### 3. Redact Sensitive Data
Never log:
- Passwords
- API keys
- Tokens
- Credit card numbers
- Personal identifiable information (when not necessary)

The middleware automatically redacts common sensitive fields.

### 4. Use Structured Logging
Include key=value pairs for easy searching:
```python
log_authentication_success(
    user=user,
    request_ip=ip,
    extra_info={'method': 'oauth', 'provider': 'google'}
)
```

### 5. Log Exceptions with Traceback
```python
try:
    risky_operation()
except Exception as e:
    logger.error(f"Operation failed: {e}", exc_info=True)
    raise
```

## Production Considerations

### Environment-Specific Settings

**Development:**
- Console output enabled
- DEBUG level logs
- Verbose formatting
- Small file rotation limits

**Production:**
- Console output minimal or disabled
- INFO level and above
- JSON formatting for log aggregation
- Larger file rotation limits
- Consider sending logs to centralized logging service

### Log Aggregation

For production, consider integrating with:
- **ELK Stack** (Elasticsearch, Logstash, Kibana)
- **CloudWatch** (AWS)
- **Stackdriver** (Google Cloud)
- **Splunk**
- **Datadog**

The JSON formatter is designed for easy integration with these services.

### Security

1. **File Permissions**: Ensure log files are readable only by the application
2. **Log Rotation**: Regularly rotate and archive logs
3. **Sensitive Data**: Never log passwords or tokens
4. **Audit Logs**: Keep security logs for compliance (consider longer retention)

## Monitoring and Alerts

Set up alerts for:
- ERROR and CRITICAL level logs
- Multiple failed authentication attempts
- Unusual spike in 500 errors
- Security events

## Troubleshooting

### Logs not appearing?
1. Check `LOGS_DIR` exists: `auth_service/logs/`
2. Check file permissions
3. Verify middleware is enabled in `MIDDLEWARE` setting
4. Check logger level configuration

### Too verbose?
1. Increase log level (DEBUG → INFO → WARNING)
2. Disable DEBUG logs in production
3. Adjust specific logger levels

### Need more detail?
1. Decrease log level (WARNING → INFO → DEBUG)
2. Add more context to log messages
3. Enable request body logging (be careful with sensitive data)

## Quick Reference

### Import Logging Utilities
```python
from common.utils.logging import (
    get_logger,
    log_authentication_success,
    log_authentication_failure,
    log_token_generation,
    log_user_registration,
    log_profile_update,
    log_security_event,
    get_client_ip,
)
```

### Get Client IP
```python
ip = get_client_ip(request)
```

### Log with Context
```python
logger = get_logger(__name__)
logger.info(f"Action performed | user_id={user.id} | resource_id={id}")
```

### View Logs in Real-Time
```bash
# General logs
tail -f auth_service/logs/auth_service.log

# Authentication logs
tail -f auth_service/logs/authentication.log

# Errors only
tail -f auth_service/logs/errors.log

# Security events
tail -f auth_service/logs/security.log
```

### Search Logs
```bash
# Find all logs for user ID 123
grep "user_id=123" auth_service/logs/auth_service.log

# Find all ERROR level logs
grep "ERROR" auth_service/logs/auth_service.log

# Find failed login attempts
grep "Authentication failed" auth_service/logs/authentication.log
```

## Files Created

```
auth_service/
├── auth_service/
│   ├── logs/
│   │   ├── .gitignore          # Ignores log files
│   │   └── .keep               # Keeps directory in git
│   └── settings/
│       └── base.py             # Logging configuration (already exists)
├── common/
│   ├── middleware/
│   │   ├── __init__.py         # Middleware exports
│   │   └── logging.py          # Request logging middleware
│   ├── utils/
│   │   ├── __init__.py         # Utility exports
│   │   └── logging.py          # Logging helper functions
│   └── LOGGING_USAGE_GUIDE.md  # Detailed usage guide
└── LOGGING_REFERENCE.md        # This file
```

## Next Steps

1. **Test the logging system**:
   ```bash
   python manage.py runserver
   # Make some API requests and check logs/
   ```

2. **Add logging to your views**:
   ```python
   from common.utils.logging import get_logger
   logger = get_logger(__name__)
   ```

3. **Use structured logging functions**:
   ```python
   from common.utils.logging import log_authentication_success
   ```

4. **Monitor logs during development**:
   ```bash
   tail -f auth_service/logs/auth_service.log
   ```

## Support

For detailed examples, see: `common/LOGGING_USAGE_GUIDE.md`

For configuration details, see: `auth_service/settings/base.py` (lines 327-573)

# Custom Exceptions Implementation Guide

## Overview

The `exceptions.py` file provides a comprehensive set of custom exceptions for the Django REST Framework API. These exceptions are designed to:

1. Provide consistent error responses across all endpoints
2. Enable automatic logging and error tracking
3. Simplify error handling in views and serializers
4. Maintain security best practices

## Architecture

### Exception Hierarchy

```
APIException (DRF Base)
├── TokenException
│   ├── InvalidTokenException
│   ├── TokenExpiredException
│   ├── TokenBlacklistedException
│   ├── TokenNotProvidedException
│   ├── RefreshTokenRequiredException
│   └── TokenAlreadyUsedException
├── InvalidCredentialsException
├── PermissionDeniedException
│   └── InsufficientPermissionsException
├── AccountDisabledException
├── AccountNotVerifiedException
├── UserNotFound
├── ProfileNotFound
├── ProfileAlreadyExists
├── DuplicateUserException
├── ValidationFailedException
│   ├── InvalidEmailException
│   ├── InvalidPasswordException
│   ├── WeakPasswordException
│   ├── PasswordMismatchException
│   └── InvalidPhoneException
├── RateLimitExceededException
│   └── LoginAttemptExceededException
├── ExternalServiceException
│   └── EmailSendingException
├── DatabaseException
├── InvalidStateException
└── OperationNotAllowedException
```

## Integration Points

### 1. Settings Configuration

**File**: `auth_service/settings/base.py`

The custom exception handler is configured in `REST_FRAMEWORK`:

```python
REST_FRAMEWORK = {
    'EXCEPTION_HANDLER': 'common.exceptions.custom_exception_handler',
    # ... other settings
}
```

**What it does**:

- Automatically catches all API exceptions
- Converts them to standardized JSON responses
- Logs exception details with context
- Maintains consistent error format

### 2. Response Format

When an exception is raised, the response follows this format:

```json
{
  "success": false,
  "message": "Error message describing what happened",
  "error_code": "error_code_for_frontend",
  "status_code": 401
}
```

For validation errors:

```json
{
  "success": false,
  "message": "Validation failed",
  "error_code": "validation_failed",
  "errors": {
    "email": "Invalid email format",
    "password": "Password too weak"
  }
}
```

## Exception Categories & Usage

### 1. Authentication & Token Exceptions

#### InvalidTokenException

**When**: Token signature is invalid or corrupted

```python
from common.exceptions import InvalidTokenException

def decode_token(token):
    try:
        decoded = jwt.decode(token, key, algorithms=['RS256'])
    except jwt.InvalidSignatureError:
        raise InvalidTokenException(detail="Token signature does not match")
```

**Response**:

```json
{
  "success": false,
  "message": "Invalid or malformed token",
  "error_code": "invalid_token",
  "status": 401
}
```

#### TokenExpiredException

**When**: Access token or refresh token has expired

```python
from common.exceptions import TokenExpiredException

if datetime.now() > token_expiry:
    raise TokenExpiredException()
```

#### TokenBlacklistedException

**When**: Token has been revoked (after logout or rotation)

```python
from common.exceptions import TokenBlacklistedException

if is_token_blacklisted(token):
    raise TokenBlacklistedException()
```

#### TokenNotProvidedException

**When**: Endpoint requires token but none provided

```python
from common.exceptions import TokenNotProvidedException

if not request.headers.get('Authorization'):
    raise TokenNotProvidedException()
```

#### TokenAlreadyUsedException

**When**: Attempting to reuse a refresh token

```python
from common.exceptions import TokenAlreadyUsedException

if refresh_token_already_used:
    raise TokenAlreadyUsedException()
```

### 2. Credential Exceptions

#### InvalidCredentialsException

**When**: Login credentials are wrong

```python
from common.exceptions import InvalidCredentialsException

if not user or not user.check_password(password):
    raise InvalidCredentialsException()
```

**Response**:

```json
{
  "success": false,
  "message": "Invalid username or password",
  "error_code": "invalid_credentials",
  "status": 401
}
```

### 3. Account Exceptions

#### AccountDisabledException

**When**: User account is disabled/suspended

```python
from common.exceptions import AccountDisabledException

if not user.is_active:
    raise AccountDisabledException()
```

#### AccountNotVerifiedException

**When**: User hasn't verified email yet

```python
from common.exceptions import AccountNotVerifiedException

if not user.is_verified:
    raise AccountNotVerifiedException()
```

#### UserNotFound

**When**: User ID in token doesn't exist in database

```python
from common.exceptions import UserNotFound

try:
    user = User.objects.get(id=user_id)
except User.DoesNotExist:
    raise UserNotFound()
```

### 4. Profile Exceptions

#### ProfileNotFound

**When**: User profile doesn't exist

```python
from common.exceptions import ProfileNotFound

try:
    profile = UserProfile.objects.get(user=user)
except UserProfile.DoesNotExist:
    raise ProfileNotFound()
```

#### ProfileAlreadyExists

**When**: Attempting to create profile that already exists

```python
from common.exceptions import ProfileAlreadyExists

if UserProfile.objects.filter(user=user).exists():
    raise ProfileAlreadyExists()
```

#### DuplicateUserException

**When**: Email or username already registered

```python
from common.exceptions import DuplicateUserException

if User.objects.filter(email=email).exists():
    raise DuplicateUserException()
```

### 5. Validation Exceptions

#### ValidationFailedException

**Generic validation failure** - use for any validation error

```python
from common.exceptions import ValidationFailedException

if not validate_data(data):
    raise ValidationFailedException(
        detail="Data validation failed",
        errors={'field': 'error message'}
    )
```

#### InvalidEmailException

**When**: Email format is invalid or already registered

```python
from common.exceptions import InvalidEmailException

if not is_valid_email(email):
    raise InvalidEmailException()
```

#### InvalidPasswordException

**When**: Password doesn't meet security requirements

```python
from common.exceptions import InvalidPasswordException

# Password must:
# - Be at least 8 characters
# - Have uppercase, lowercase, number, special char

if not validate_password(password):
    raise InvalidPasswordException()
```

#### WeakPasswordException

**When**: Password is too weak

```python
from common.exceptions import WeakPasswordException

if password_entropy < MIN_ENTROPY:
    raise WeakPasswordException()
```

#### PasswordMismatchException

**When**: Password and confirm password don't match

```python
from common.exceptions import PasswordMismatchException

if password != confirm_password:
    raise PasswordMismatchException()
```

### 6. Permission Exceptions

#### PermissionDeniedException

**When**: User lacks required permissions

```python
from common.exceptions import PermissionDeniedException

if not user.is_admin:
    raise PermissionDeniedException()
```

#### InsufficientPermissionsException

**When**: User has insufficient specific permissions

```python
from common.exceptions import InsufficientPermissionsException

if not user.has_perm('profile.change_profile'):
    raise InsufficientPermissionsException()
```

### 7. Rate Limiting Exceptions

#### RateLimitExceededException

**When**: General rate limit exceeded

```python
from common.exceptions import RateLimitExceededException

if requests_this_hour > LIMIT:
    raise RateLimitExceededException()
```

#### LoginAttemptExceededException

**When**: Too many failed login attempts

```python
from common.exceptions import LoginAttemptExceededException

if failed_login_attempts >= MAX_ATTEMPTS:
    raise LoginAttemptExceededException()
```

### 8. External Service Exceptions

#### EmailSendingException

**When**: Email sending fails

```python
from common.exceptions import EmailSendingException

try:
    send_verification_email(user)
except Exception:
    raise EmailSendingException()
```

#### ExternalServiceException

**When**: Other external service fails

```python
from common.exceptions import ExternalServiceException

try:
    result = external_api_call()
except requests.RequestException:
    raise ExternalServiceException()
```

### 9. Database Exceptions

#### DatabaseException

**When**: Database operation fails

```python
from common.exceptions import DatabaseException

try:
    user.save()
except IntegrityError:
    raise DatabaseException()
```

### 10. Business Logic Exceptions

#### InvalidStateException

**When**: Operation violates business logic state

```python
from common.exceptions import InvalidStateException

if user.status != 'active':
    raise InvalidStateException(
        detail="Cannot perform this action in current status"
    )
```

#### OperationNotAllowedException

**When**: Operation is not allowed

```python
from common.exceptions import OperationNotAllowedException

if user.is_system_user:
    raise OperationNotAllowedException(
        detail="Cannot modify system users"
    )
```

## Real-World Examples

### Example 1: Login View

```python
from rest_framework.views import APIView
from common.exceptions import (
    InvalidCredentialsException,
    AccountDisabledException,
    AccountNotVerifiedException
)
from common.responses import AuthResponse

class LoginView(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        try:
            # Find user
            user = User.objects.get(email=email)

            # Check if active
            if not user.is_active:
                raise AccountDisabledException()

            # Check if verified
            if not user.is_email_verified:
                raise AccountNotVerifiedException()

            # Check password
            if not user.check_password(password):
                raise InvalidCredentialsException()

            # Generate tokens
            tokens = generate_tokens(user)

            return AuthResponse.login_success(
                tokens=tokens,
                user_data=UserSerializer(user).data
            )

        except User.DoesNotExist:
            # Never reveal if user exists
            raise InvalidCredentialsException()
        # All other exceptions are handled by custom_exception_handler
```

### Example 2: Profile Update View

```python
from rest_framework.views import APIView
from rest_framework import permissions
from common.exceptions import (
    ProfileNotFound,
    ValidationFailedException,
    PermissionDeniedException
)
from common.responses import ProfileResponse

class UserProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def put(self, request):
        try:
            profile = UserProfile.objects.get(user=request.user)
        except UserProfile.DoesNotExist:
            raise ProfileNotFound()

        serializer = UserProfileUpdateSerializer(
            profile,
            data=request.data,
            partial=True
        )

        if not serializer.is_valid():
            raise ValidationFailedException(
                detail="Profile update failed",
                errors=serializer.errors
            )

        serializer.save()

        return ProfileResponse.profile_update_success(
            profile_data=serializer.data
        )
```

### Example 3: Token Refresh View

```python
from rest_framework.views import APIView
from common.exceptions import (
    TokenNotProvidedException,
    TokenBlacklistedException,
    TokenAlreadyUsedException,
    InvalidTokenException
)
from common.responses import AuthResponse

class RefreshTokenView(APIView):
    def post(self, request):
        refresh_token = request.data.get('refresh')

        if not refresh_token:
            raise TokenNotProvidedException()

        # Check if blacklisted
        if is_token_blacklisted(refresh_token):
            raise TokenBlacklistedException()

        # Check if already used (rotation tracking)
        if is_refresh_token_used(refresh_token):
            raise TokenAlreadyUsedException()

        try:
            new_tokens = refresh_tokens(refresh_token)
        except jwt.ExpiredSignatureError:
            raise TokenExpiredException()
        except jwt.InvalidSignatureError:
            raise InvalidTokenException()

        return AuthResponse.token_refresh_success(tokens=new_tokens)
```

## Error Codes Reference

| Error Code                | Status | Meaning                               |
| ------------------------- | ------ | ------------------------------------- |
| `invalid_token`           | 401    | Token signature invalid               |
| `token_expired`           | 401    | Token has expired                     |
| `token_blacklisted`       | 401    | Token has been revoked                |
| `token_required`          | 401    | Token not provided                    |
| `refresh_token_required`  | 401    | Refresh token not provided            |
| `token_already_used`      | 401    | Refresh token already used (rotation) |
| `invalid_credentials`     | 401    | Wrong username/password               |
| `permission_denied`       | 403    | No permission to perform action       |
| `account_disabled`        | 403    | Account is disabled                   |
| `account_not_verified`    | 403    | Email not verified                    |
| `user_not_found`          | 404    | User doesn't exist                    |
| `profile_not_found`       | 404    | Profile doesn't exist                 |
| `profile_already_exists`  | 400    | Profile already exists                |
| `duplicate_user`          | 400    | Email/username already registered     |
| `validation_failed`       | 400    | Data validation failed                |
| `invalid_email`           | 400    | Invalid email format                  |
| `invalid_password`        | 400    | Password requirements not met         |
| `weak_password`           | 400    | Password too weak                     |
| `password_mismatch`       | 400    | Passwords don't match                 |
| `rate_limit_exceeded`     | 429    | Too many requests                     |
| `login_attempts_exceeded` | 429    | Too many login attempts               |
| `email_sending_failed`    | 502    | Email service unavailable             |
| `database_error`          | 500    | Database operation failed             |
| `external_service_error`  | 502    | External service unavailable          |
| `invalid_state`           | 400    | Invalid operation state               |
| `operation_not_allowed`   | 400    | Operation not allowed                 |

## Logging

All exceptions are automatically logged with:

- Exception type and message
- HTTP status code
- User who triggered the error
- Request path and method
- Full stack trace (for unexpected errors)

**Log example**:

```
WARNING common.exceptions: API Exception: InvalidTokenException - Invalid or malformed token
extra: {
    'exception_type': 'InvalidTokenException',
    'status_code': 401,
    'user': <User: john@example.com>,
    'path': '/api/profile/',
    'method': 'GET'
}
```

## Best Practices

1. **Use specific exceptions** - Choose the most specific exception that applies
2. **Don't expose internals** - Never include database errors in user-facing messages
3. **Consistent messaging** - Use similar language for similar errors
4. **Log context** - Let the handler log; focus on user feedback
5. **Security first** - For auth errors, never confirm which field is wrong (e.g., "Invalid username or password" not "User not found")
6. **Test thoroughly** - Ensure exceptions are raised in all error paths

## Testing Exceptions

```python
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from common.exceptions import InvalidTokenException

class ExceptionHandlingTest(TestCase):
    def test_invalid_token_returns_401(self):
        client = APIClient()
        response = client.get(
            '/api/profile/',
            HTTP_AUTHORIZATION='Bearer invalid_token'
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(response.data['success'])
        self.assertEqual(response.data['error_code'], 'invalid_token')
```

## Troubleshooting

**Q: Exception not caught by custom handler?**
A: Ensure the EXCEPTION_HANDLER is configured in settings.py

**Q: Response format inconsistent?**
A: Use exception classes from `common.exceptions`, not generic Django exceptions

**Q: Need custom exception?**
A: Inherit from `APIException` and follow the pattern in `exceptions.py`

**Q: Want to test specific exception?**
A: Use `assertRaises` in tests or manually raise in view

## Summary

The `exceptions.py` module provides:
✅ 20+ custom exceptions for different scenarios
✅ Automatic logging and error tracking
✅ Consistent JSON response format
✅ Security-first error handling
✅ Easy integration with DRF views
✅ Clear error codes for frontend

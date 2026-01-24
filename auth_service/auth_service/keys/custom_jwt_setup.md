# Custom JWT Setup Documentation

## Overview
This authentication service now includes custom JWT tokens with additional user claims beyond the default user_id.

## Custom Claims Included

Every JWT token (both access and refresh) now includes:
- `user_id` - User's UUID (default)
- `username` - User's username (NEW)
- `email` - User's email address
- `full_name` - User's full name
- `is_staff` - Staff status flag

## Implementation Details

### 1. Custom Token Serializer
**File**: `apps/users/serializers/custom_token.py`

- `CustomTokenObtainPairSerializer` - Extends SimpleJWT's serializer to add custom claims
- `get_tokens_for_user()` - Helper function to generate tokens with all custom claims

### 2. Token Service Updates
**File**: `apps/users/services/token_service.py`

Updated methods:
- `issue_tokens()` - Now uses custom token generation
- `create_access_token()` - Includes username and full_name in access tokens
- `refresh_tokens()` - Maintains custom claims during token rotation

### 3. JWT Settings
**File**: `auth_service/settings/base.py`

Added configuration:
```python
"TOKEN_OBTAIN_SERIALIZER": "apps.users.serializers.custom_token.CustomTokenObtainPairSerializer"
```

### 4. Custom Authentication Class
**File**: `common/authentication/jwt.py`

- `CustomJWTAuthentication` - Validates custom claims (e.g., username consistency)
- `decode_token()` - Utility to decode and extract custom claims from tokens

## Usage Examples

### 1. Login/Register - Issue Tokens
```python
from apps.users.services.token_service import TokenService

# After user authentication
tokens = TokenService.issue_tokens(user)
# Returns: {"access": "...", "refresh": "..."}
```

### 2. Decode Token to Get Custom Claims
```python
from common.authentication.jwt import decode_token

claims = decode_token(access_token)
# Returns:
# {
#     'user_id': '...',
#     'username': 'johndoe',
#     'email': 'john@example.com',
#     'full_name': 'John Doe',
#     'is_staff': False,
#     'exp': ...,
#     'iat': ...,
#     'jti': '...'
# }
```

### 3. Verify Token in Views
```python
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

class ProtectedView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        # Access custom claims from request.user
        username = request.user.username
        email = request.user.email
        
        # Or decode the token manually
        token = request.META.get('HTTP_AUTHORIZATION', '').split(' ')[1]
        claims = decode_token(token)
        
        return Response({'username': claims['username']})
```

## Token Structure

### Access Token Payload
```json
{
  "token_type": "access",
  "exp": 1737748800,
  "iat": 1737747900,
  "jti": "...",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "username": "johndoe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "is_staff": false
}
```

### Refresh Token Payload
```json
{
  "token_type": "refresh",
  "exp": 1738352700,
  "iat": 1737747900,
  "jti": "...",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "username": "johndoe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "is_staff": false
}
```

## Security Notes

1. **Username Validation**: The `CustomJWTAuthentication` class validates that the username in the token matches the user's current username. This prevents token reuse if username changes.

2. **Token Rotation**: When refreshing tokens, custom claims are regenerated from the database to ensure they're always up-to-date.

3. **Sensitive Data**: Avoid adding sensitive information to JWT claims as they can be decoded without verification.

## Testing

You can test the custom JWT setup using:

```python
# In Django shell
from django.contrib.auth import get_user_model
from apps.users.services.token_service import TokenService
from common.authentication.jwt import decode_token

User = get_user_model()
user = User.objects.first()

# Generate tokens
tokens = TokenService.issue_tokens(user)

# Decode and verify claims
claims = decode_token(tokens['access'])
print(claims)
# Should show username, email, full_name, is_staff
```

## Future Enhancements

Consider adding:
- User roles/permissions as claims
- Team/organization ID for multi-tenancy
- Custom expiration times based on user type
- Token versioning for forced invalidation

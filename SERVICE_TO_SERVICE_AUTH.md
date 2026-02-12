# Service-to-Service Authentication Guide

## Overview

This system implements secure service-to-service authentication using service tokens. This is **separate** from user JWT authentication and allows services to securely communicate with each other.

## How It Works

### 1. Service Tokens
Each service has:
- **Service Token**: A secret token that identifies the service (like an API key)
- **Service Name**: The name identifier of the service (e.g., "sample_service", "auth_service")

### 2. Authentication Flow

```
┌─────────────────┐                                 ┌─────────────────┐
│ Sample Service  │                                 │  Auth Service   │
│  (Caller)       │                                 │  (Receiver)     │
└────────┬────────┘                                 └────────┬────────┘
         │                                                    │
         │  1. Make HTTP Request                             │
         │     Headers:                                      │
         │     - X-Service-Token: sample-service-secret-token│
         │     - X-Service-Name: sample_service              │
         │     - Authorization: Bearer <user-jwt> (optional) │
         ├──────────────────────────────────────────────────►│
         │                                                    │
         │                    2. Middleware validates:       │
         │                       - Check both headers exist  │
         │                       - Verify service_name in    │
         │                         ALLOWED_SERVICES          │
         │                       - Verify token matches      │
         │                                                    │
         │  3. Response (if valid)                           │
         │◄──────────────────────────────────────────────────┤
         │                                                    │
         │  OR 403 Forbidden (if invalid)                    │
         │◄──────────────────────────────────────────────────┤
```

### 3. Configuration

#### sample_service/settings.py:
```python
# This service's credentials for calling other services
SERVICE_TOKEN = "sample-service-secret-token-2024"
SERVICE_NAME = "sample_service"

# Services allowed to call THIS service
ALLOWED_SERVICES = {
    "auth_service": "auth-service-secret-token-2024",
}
```

#### auth_service/settings/base.py:
```python
# This service's credentials for calling other services
SERVICE_TOKEN = "auth-service-secret-token-2024"
SERVICE_NAME = "auth_service"

# Services allowed to call THIS service
ALLOWED_SERVICES = {
    "sample_service": "sample-service-secret-token-2024",
}
```

## Dual Authentication System

This system supports **both** types of authentication:

### 1. Service-to-Service Authentication (NEW)
- Used when one service calls another service
- Headers: `X-Service-Token` and `X-Service-Name`
- Validates the calling service is authorized
- Independent of user authentication

### 2. User JWT Authentication (EXISTING)
- Used when users make requests through a service
- Header: `Authorization: Bearer <jwt-token>`
- Validates the user's identity
- Works as before, unchanged

### Combined Example
When sample_service makes a request to auth_service on behalf of a user:

```python
headers = {
    # Service authentication (validates sample_service)
    'X-Service-Token': 'sample-service-secret-token-2024',
    'X-Service-Name': 'sample_service',
    
    # User authentication (validates the user)
    'Authorization': 'Bearer eyJ0eXAiOiJKV1QiLCJhbGc...'
}
```

## Security Features

### 1. Token Validation
- Service token must match exactly
- Service name must be in ALLOWED_SERVICES
- Both headers required if either is present

### 2. Error Responses
```json
// Missing service name
{
    "error": "Service authentication failed",
    "detail": "Both X-Service-Token and X-Service-Name headers are required for service requests"
}

// Unknown service
{
    "error": "Service authentication failed",
    "detail": "Service 'unknown_service' is not authorized"
}

// Invalid token
{
    "error": "Service authentication failed",
    "detail": "Invalid service token"
}
```

### 3. Environment Variables (Production)
Never hardcode tokens in production. Use environment variables:

```bash
# .env file
SERVICE_TOKEN=your-secure-random-token-here
SERVICE_NAME=sample_service

# Allowed service tokens
AUTH_SERVICE_TOKEN=auth-service-secure-token
```

## Usage Examples

### 1. Making Service Calls (sample_service → auth_service)

The `AuthServiceClient` automatically adds service authentication headers:

```python
from services.clients import AuthServiceClient

# Create client
client = AuthServiceClient()

# Make request (service headers added automatically)
user_data = client.get_user_profile(access_token="user-jwt-token")
```

### 2. Manual Service Requests

```python
import requests
from django.conf import settings

headers = {
    'X-Service-Token': settings.SERVICE_TOKEN,
    'X-Service-Name': settings.SERVICE_NAME,
}

response = requests.get(
    'http://localhost:8000/api/some-endpoint/',
    headers=headers
)
```

### 3. Checking if Request is From a Service (in views)

```python
from rest_framework.views import APIView
from rest_framework.response import Response

class MyView(APIView):
    def get(self, request):
        if request.is_service_request:
            # Request came from another service
            service_name = request.service_name
            return Response({
                'message': f'Hello from service: {service_name}'
            })
        else:
            # Regular user request
            return Response({'message': 'Hello user'})
```

## Architecture Decisions

### Why Separate from JWT?
1. **Different Purposes**: JWT authenticates USERS, service tokens authenticate SERVICES
2. **Different Lifespans**: User tokens expire quickly (15min), service tokens are long-lived
3. **Different Validation**: User tokens validated against auth_service, service tokens validated locally
4. **Flexibility**: Can have service calls without user context (scheduled jobs, health checks, etc.)

### Why Not Use JWT for Services?
1. Services don't "log in" - they're always trusted
2. No need for token refresh/rotation complexity
3. Simpler validation (string comparison vs crypto verification)
4. Service identity is static, not dynamic like users

## Production Considerations

### 1. Token Rotation
Implement a strategy to rotate service tokens:
- Store tokens in secure secret management (AWS Secrets Manager, HashiCorp Vault)
- Support multiple valid tokens during rotation period
- Coordinate updates across services

### 2. Token Generation
Use cryptographically secure random tokens:

```python
import secrets

# Generate a secure token
token = secrets.token_urlsafe(32)
print(token)  # Use this as your SERVICE_TOKEN
```

### 3. Monitoring
Log service authentication attempts:
- Track which services call each other
- Alert on unknown service attempts
- Monitor for token misuse

### 4. Network Security
Service tokens are a second layer of defense:
- Primary: Network isolation (VPC, private networks)
- Secondary: Service token authentication
- Tertiary: mTLS for encrypted communication

## Troubleshooting

### Service Calls Failing with 403

1. **Check both headers are sent**:
   ```python
   # Both required
   X-Service-Token: sample-service-secret-token-2024
   X-Service-Name: sample_service
   ```

2. **Verify service is allowed**:
   ```python
   # In receiving service's settings
   ALLOWED_SERVICES = {
       'sample_service': 'sample-service-secret-token-2024',
   }
   ```

3. **Check token matches exactly**:
   ```python
   # Calling service's token
   SERVICE_TOKEN = "sample-service-secret-token-2024"
   
   # Must match receiving service's ALLOWED_SERVICES entry
   ALLOWED_SERVICES = {
       'sample_service': 'sample-service-secret-token-2024',  # Same token!
   }
   ```

### CORS Errors

Ensure service headers are allowed:
```python
CORS_ALLOW_HEADERS = [
    # ... other headers
    'x-service-token',
    'x-service-name',
]
```

## Files Modified/Created

### New Files:
- `sample_service/common/middleware/service_auth.py` - Service authentication middleware
- `auth_service/common/middleware/service_auth.py` - Service authentication middleware

### Modified Files:
- `sample_service/sample_service/settings.py` - Added service token configuration
- `auth_service/auth_service/settings/base.py` - Added service token configuration
- `sample_service/services/clients.py` - Updated to include service headers
- Both services: Updated MIDDLEWARE to include ServiceAuthenticationMiddleware
- Both services: Updated CORS_ALLOW_HEADERS to include service headers

## Next Steps

1. **Generate Secure Tokens**: Replace default tokens with secure random tokens
2. **Set Environment Variables**: Move tokens to .env files
3. **Add More Services**: Extend ALLOWED_SERVICES as you add more microservices
4. **Implement Logging**: Add logging to track service-to-service calls
5. **Add Rate Limiting**: Consider rate limiting per service
6. **Implement Token Rotation**: Set up automated token rotation

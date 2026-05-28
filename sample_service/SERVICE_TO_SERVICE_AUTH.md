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

---

## Important: Service Token vs User Token

### They Are NOT Replacements - Both Are Needed!

**Common Misunderstanding:**
❌ **WRONG**: "Service tokens replace user tokens"
✅ **CORRECT**: "Service tokens authenticate the SERVICE, user tokens authenticate the USER"

They are **complementary**, not replacements!

### Service Token (NEW)

**Purpose**: Authenticates which SERVICE is making the call

**Headers**:

```
X-Service-Token: sample-service-secret-token-2024
X-Service-Name: sample_service
```

**What it proves**: "I am sample_service and I'm authorized to call you"

**Used for**: Service-to-service authentication at the middleware level

### User Token (EXISTING - Still Needed!)

**Purpose**: Authenticates which USER the request is about

**Header**:

```
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...
```

**What it proves**: "Get data for user_id=123 (from JWT payload)"

**Used for**: User-specific operations

### When To Use Each Token

#### ✅ BOTH Tokens (Service + User)

**Use case**: Service makes request on behalf of a user

**Example**: Sample service calls auth_service to get user profile

```python
# sample_service calls auth_service
headers = {
    'X-Service-Token': 'sample-service-token',  # ← Proves I'm sample_service
    'X-Service-Name': 'sample_service',          # ← Proves I'm allowed to call
    'Authorization': 'Bearer user-jwt-token',    # ← Get data for THIS user
}

# Auth service receives request:
# ✓ Middleware validates: sample_service is allowed (service auth)
# ✓ View validates: user token is valid (user auth)
# ✓ Returns: data for user_id from JWT
```

**Methods that need BOTH**:

- `get_user_profile(access_token)` - needs to know WHICH user
- `get_user_sessions(access_token)` - needs to know WHICH user
- Any user-specific data fetch

#### ✅ Service Token ONLY

**Use case**: Pure service-to-service communication (no specific user)

**Example**: Health check, batch processing, service status

```python
headers = {
    'X-Service-Token': 'sample-service-token',  # ← Proves I'm sample_service
    'X-Service-Name': 'sample_service',          # ← Proves I'm allowed to call
    # NO Authorization header - not about a specific user
}
```

**Methods that need ONLY service token**:

- Health checks
- Service statistics
- Batch operations
- Admin operations (service-level, not user-level)

### Current Implementation is CORRECT!

The code in `services/clients.py` is correct:

```python
def _make_request(self, method, endpoint, token=None, data=None, params=None):
    headers = {}

    # Always add service authentication
    headers['X-Service-Token'] = settings.SERVICE_TOKEN
    headers['X-Service-Name'] = settings.SERVICE_NAME

    # Optionally add user token (if provided)
    if token:
        headers['Authorization'] = f'Bearer {token}'
```

**Why this is correct**:

- Service headers are ALWAYS added (for service auth)
- User token is OPTIONAL (only for user-specific requests)
- They work together, not as replacements

### Example: Get User Profile Flow

```
User Browser → sample_service → auth_service

1. User sends request to sample_service:
   Authorization: Bearer <user-jwt>

2. sample_service validates token locally ✓

3. sample_service calls auth_service with:
   X-Service-Token: sample-service-token    ← "I'm sample_service"
   X-Service-Name: sample_service            ← "I'm allowed to call"
   Authorization: Bearer <user-jwt>          ← "Get data for THIS user"

4. auth_service middleware validates:
   - Is sample_service allowed? ✓ (checks ALLOWED_SERVICES)
   - Is token correct? ✓ (compares with expected token)

5. auth_service view validates:
   - Is user JWT valid? ✓
   - Extract user_id from JWT
   - Return profile for that user_id

6. sample_service returns data to user
```

**Why we need BOTH tokens**:

- **Service token**: Without this, auth_service would reject the request (403 Forbidden - "You're not an allowed service")
- **User token**: Without this, auth_service wouldn't know WHICH user's profile to return

### Summary Table

| Scenario           | Service Token | User Token    | Example                    |
| ------------------ | ------------- | ------------- | -------------------------- |
| User profile fetch | ✅ Required   | ✅ Required   | `get_user_profile(token)`  |
| User sessions      | ✅ Required   | ✅ Required   | `get_user_sessions(token)` |
| Health check       | ✅ Required   | ❌ Not needed | `health_check()`           |
| Service stats      | ✅ Required   | ❌ Not needed | `get_statistics()`         |
| Batch job          | ✅ Required   | ❌ Not needed | `process_batch()`          |

**Bottom line**: DON'T remove user token handling - it's still needed!

### When You DON'T Need User Token

Add methods for pure service operations:

```python
# In AuthServiceClient
def get_service_statistics(self):
    """
    Get service statistics - no user needed
    """
    return self._make_request(
        method='GET',
        endpoint='/api/admin/statistics/',
        # No token parameter - pure service request
    )

def sync_service_configuration(self):
    """
    Sync configuration between services
    """
    return self._make_request(
        method='GET',
        endpoint='/api/admin/config/',
        # No token parameter
    )
```

These requests would only have service headers, no user JWT.

---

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

## Testing with Postman/cURL

### Complete API Testing Guide

#### Step 1: Get User JWT Token First

**Endpoint**: `POST http://localhost:8000/api/auth/login/`

**Headers**:

```
Content-Type: application/json
```

**Body** (raw JSON):

```json
{
  "identifier": "sangam@gmail.com",
  "password": "Sangam@2004"
}
```

**Expected Response**:

```json
{
  "message": "Login successful",
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJ1c2VybmFtZSI6InNhbmdhbSIsImVtYWlsIjoic2FuZ2FtQGdtYWlsLmNvbSIsImV4cCI6MTcwNzc0NTIzNH0...",
  "refresh_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "email": "sangam@gmail.com",
    "username": "sangam",
    "full_name": "Sangam",
    "is_staff": false
  }
}
```

💡 **Save the `access_token`** - you'll need it for subsequent requests!

---

#### Step 2: Test Service-to-Service Communication

### Scenario A: Service Call WITH User Context

**Use Case**: Fetch user profile from auth_service (needs to know WHICH user)

**Endpoint**: `GET http://localhost:8001/api/services/user-profile/`

**Headers**:

```
Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
```

_(Use the access_token from Step 1)_

**Body**: None (GET request)

**What Happens**:

1. Client sends request to sample_service with user JWT
2. sample_service validates JWT locally ✓
3. sample_service calls auth_service with:
   - `X-Service-Token: sample-service-secret-token-2024` (auto-added)
   - `X-Service-Name: sample_service` (auto-added)
   - `Authorization: Bearer <user-jwt>` (passed through)
4. auth_service middleware validates service token ✓
5. auth_service view validates user JWT and returns profile for that user

**Expected Response**:

```json
{
  "source": "auth_service",
  "profile": {
    "id": 1,
    "user_id": 1,
    "bio": "Software developer",
    "avatar": "http://localhost:8000/media/avatars/user.jpg",
    "phone": "+1234567890",
    "location": "New York",
    "website": "https://example.com",
    "created_at": "2026-02-01T10:00:00Z",
    "updated_at": "2026-02-12T14:30:00Z"
  },
  "fetched_by": "sample_service",
  "communication": "service-to-service HTTP request"
}
```

**Console Output** (watch both terminals):

```
[SAMPLE_SERVICE] Making request to AUTH_SERVICE
URL: http://127.0.0.1:8000/api/auth/profile/
Service Name: sample_service
Has Service Token: True
Has User JWT Token: True

[AUTH_SERVICE] Incoming Request to /api/auth/profile/
Service Name: sample_service
✅ [AUTH_SERVICE] Service 'sample_service' authenticated successfully

🔄 [AUTH_SERVICE] Profile request from service: sample_service
   User ID: 1
   User Email: sangam@gmail.com

✅ [SAMPLE_SERVICE] Response received from AUTH_SERVICE
Status: 200
```

---

### Scenario B: Direct Service-to-Service (NO User Context)

**Use Case**: Health check between services (no specific user)

**Endpoint**: `GET http://localhost:8001/api/health/`

**Headers**:

```
X-Service-Token: auth-service-secret-token-2024
X-Service-Name: auth_service
```

**Body**: None

**Expected Response**:

```json
{
  "status": "healthy",
  "service": "sample_service",
  "version": "1.0.0",
  "is_service_request": true,
  "calling_service": "auth_service"
}
```

**Console Output**:

```
[SAMPLE_SERVICE] Incoming Request to /api/health/
Method: GET
Service Name: auth_service
✅ [SAMPLE_SERVICE] Service 'auth_service' authenticated successfully
```

---

### Scenario C: Public Endpoint (No Auth)

**Endpoint**: `GET http://localhost:8001/api/public/`

**Headers**: None required

**Body**: None

**Expected Response**:

```json
{
  "message": "This is a public endpoint",
  "service": "sample_service",
  "authentication_required": false
}
```

---

### Scenario D: Protected Endpoint with User Auth Only

**Endpoint**: `GET http://localhost:8001/api/test-auth/`

**Headers**:

```
Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Body**: None

**Expected Response**:

```json
{
  "message": "JWT verification successful!",
  "user_info": {
    "user_id": 1,
    "username": "sangam",
    "email": "sangam@gmail.com",
    "full_name": "Sangam",
    "is_staff": false
  },
  "token_payload": {
    "user_id": 1,
    "username": "sangam",
    "email": "sangam@gmail.com",
    "exp": 1707745234
  },
  "service": "sample_service"
}
```

---

### Error Testing

#### Test 1: Invalid Service Token

**Endpoint**: `GET http://localhost:8001/api/health/`

**Headers**:

```
X-Service-Token: wrong-token-123
X-Service-Name: auth_service
```

**Expected Response** (403 Forbidden):

```json
{
  "error": "Service authentication failed",
  "detail": "Invalid service token",
  "debug_hint": "Token mismatch - check SERVICE_TOKEN in calling service matches ALLOWED_SERVICES in this service"
}
```

---

#### Test 2: Unauthorized Service

**Endpoint**: `GET http://localhost:8001/api/health/`

**Headers**:

```
X-Service-Token: some-token
X-Service-Name: unknown_service
```

**Expected Response** (403 Forbidden):

```json
{
  "error": "Service authentication failed",
  "detail": "Service \"unknown_service\" is not authorized"
}
```

---

#### Test 3: Missing Service Headers

**Endpoint**: `GET http://localhost:8001/api/health/`

**Headers**:

```
X-Service-Token: auth-service-secret-token-2024
```

_(Only token, no service name)_

**Expected Response** (403 Forbidden):

```json
{
  "error": "Service authentication failed",
  "detail": "Both X-Service-Token and X-Service-Name headers are required for service requests"
}
```

---

#### Test 4: Expired User Token

**Endpoint**: `GET http://localhost:8001/api/test-auth/`

**Headers**:

```
Authorization: Bearer expired_token_here
```

**Expected Response** (401 Unauthorized):

```json
{
  "detail": "Token has expired"
}
```

---

### cURL Examples

#### Get JWT Token:

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "identifier": "sangam@gmail.com",
    "password": "Sangam@2004"
  }'
```

#### Service-to-Service with User Context:

```bash
curl -X GET http://localhost:8001/api/services/user-profile/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE"
```

#### Direct Service Call:

```bash
curl -X GET http://localhost:8001/api/health/ \
  -H "X-Service-Token: auth-service-secret-token-2024" \
  -H "X-Service-Name: auth_service"
```

#### Public Endpoint:

```bash
curl -X GET http://localhost:8001/api/public/
```

---

### Postman Collection Setup

#### 1. Create Environment Variables

Create a Postman environment with these variables:

| Variable               | Value                              |
| ---------------------- | ---------------------------------- |
| `auth_service_url`     | `http://localhost:8000`            |
| `sample_service_url`   | `http://localhost:8001`            |
| `access_token`         | _(will be set after login)_        |
| `refresh_token`        | _(will be set after login)_        |
| `sample_service_token` | `sample-service-secret-token-2024` |
| `auth_service_token`   | `auth-service-secret-token-2024`   |

#### 2. Login Request (Save Token)

**Request**: `POST {{auth_service_url}}/api/auth/login/`

**Headers**: `Content-Type: application/json`

**Body**:

```json
{
  "identifier": "sangam@gmail.com",
  "password": "Sangam@2004"
}
```

**Tests** (to auto-save token):

```javascript
// Save tokens to environment
const response = pm.response.json();
pm.environment.set("access_token", response.access_token);
pm.environment.set("refresh_token", response.refresh_token);

// Log for verification
console.log("Access Token:", response.access_token);
```

#### 3. Use Token in Subsequent Requests

**Headers**:

```
Authorization: Bearer {{access_token}}
```

#### 4. Pre-request Script (Auto Re-login if Expired)

Add to collection or individual requests:

```javascript
// Check if token exists
const token = pm.environment.get("access_token");

if (!token) {
  console.log("No token found, logging in...");

  pm.sendRequest(
    {
      url: pm.environment.get("auth_service_url") + "/api/auth/login/",
      method: "POST",
      header: { "Content-Type": "application/json" },
      body: {
        mode: "raw",
        raw: JSON.stringify({
          identifier: "sangam@gmail.com",
          password: "Sangam@2004",
        }),
      },
    },
    function (err, res) {
      if (err) {
        console.log("Login failed:", err);
      } else {
        const data = res.json();
        pm.environment.set("access_token", data.access_token);
        pm.environment.set("refresh_token", data.refresh_token);
        console.log("Auto-login successful!");
      }
    },
  );
}
```

---

### Quick Reference: Headers Cheat Sheet

| Scenario                           | Headers Needed                                         | Example                                          |
| ---------------------------------- | ------------------------------------------------------ | ------------------------------------------------ |
| **User Request**                   | `Authorization: Bearer <token>`                        | Client → sample_service (test-auth)              |
| **Service-to-Service (with user)** | `Authorization: Bearer <token>`                        | Client → sample_service → auth_service (profile) |
| **Service-to-Service (no user)**   | `X-Service-Token: <token>`<br>`X-Service-Name: <name>` | sample_service ↔ auth_service (health)           |
| **Public Endpoint**                | None                                                   | Anyone → sample_service (public)                 |

**Note**: The `AuthServiceClient` in sample_service automatically adds service headers (`X-Service-Token`, `X-Service-Name`) when making requests to auth_service. You only need to provide the user JWT token.

---

### Testing Service Discovery

Check which services are configured:

**Sample Service Allowed Services**:

```bash
# In sample_service directory
python -c "from sample_service.settings import ALLOWED_SERVICES; print('Allowed Services:', ALLOWED_SERVICES)"
```

**Auth Service Allowed Services**:

```bash
# In auth_service directory
python -c "from auth_service.settings.local import ALLOWED_SERVICES; print('Allowed Services:', ALLOWED_SERVICES)"
```

---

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

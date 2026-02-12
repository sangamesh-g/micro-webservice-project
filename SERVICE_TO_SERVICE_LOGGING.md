# Service-to-Service Communication Logging

## Overview

Complete logging has been set up for all service-to-service communication between `sample_service` and `auth_service`. The logging includes both **print statements** (for console visibility) and **structured logging** (for production use).

## What Gets Logged

### 1. Outgoing Requests (sample_service → auth_service)
**Location**: `sample_service/services/clients.py`

**When a service makes a request**, you'll see:
```
================================================================================
[SAMPLE_SERVICE] Making request to AUTH_SERVICE
URL: http://127.0.0.1:8000/api/auth/profile/
Method: GET
Service Name: sample_service
Has Service Token: True
Has User JWT Token: True
================================================================================
```

**On successful response**:
```
✅ [SAMPLE_SERVICE] Response received from AUTH_SERVICE
Status: 200
Response Data: {'id': 1, 'user_id': 1, 'bio': '...', ...}
```

**On errors**:
```
❌ [SAMPLE_SERVICE] CONNECTION ERROR to AUTH_SERVICE
URL: http://127.0.0.1:8000/api/auth/profile/
Error: Cannot connect - is auth_service running?
```

### 2. Incoming Requests (Middleware Authentication)

#### Auth Service Receives Request
**Location**: `auth_service/common/middleware/service_auth.py`

```
================================================================================
[AUTH_SERVICE] Incoming Request to /api/auth/profile/
Method: GET
Has Service Token: True
Has Service Name: True
Service Name: sample_service
IP: 127.0.0.1
================================================================================

✅ [AUTH_SERVICE] Service 'sample_service' authenticated successfully
```

#### Sample Service Receives Request
**Location**: `sample_service/common/middleware/service_auth.py`

```
================================================================================
[SAMPLE_SERVICE] Incoming Request to /api/health/
Method: GET
Has Service Token: True
Has Service Name: True
Service Name: auth_service
IP: 127.0.0.1
================================================================================

✅ [SAMPLE_SERVICE] Service 'auth_service' authenticated successfully
```

### 3. View-Level Logging

#### Profile Request from Another Service
**Location**: `auth_service/apps/users/views/profile.py`

```
🔄 [AUTH_SERVICE] Profile request from service: sample_service
   User ID: 1
   User Email: user@example.com
```

#### Profile Fetch Initiated
**Location**: `sample_service/services/views.py`

```
🚀 [SAMPLE_SERVICE] Initiating profile fetch for user 1

✅ [SAMPLE_SERVICE] Profile fetch completed successfully
   User ID: 1
   Profile ID: 1
```

## Error Cases

### Invalid Service Token
```
================================================================================
[AUTH_SERVICE] Incoming Request to /api/auth/profile/
Method: GET
Has Service Token: True
Has Service Name: True
Service Name: sample_service
IP: 127.0.0.1
================================================================================

❌ [AUTH_SERVICE] Service token INVALID for 'sample_service'
```

### Unauthorized Service
```
❌ [AUTH_SERVICE] Service 'unknown_service' NOT in allowed list
```

### Connection Errors
```
❌ [SAMPLE_SERVICE] CONNECTION ERROR to AUTH_SERVICE
URL: http://127.0.0.1:8000/api/auth/profile/
Error: Cannot connect - is auth_service running?
```

### HTTP Errors
```
❌ [SAMPLE_SERVICE] HTTP ERROR from AUTH_SERVICE
URL: http://127.0.0.1:8000/api/auth/profile/
Status Code: 403
Response: {"error": "Service authentication failed", ...}
```

### Timeout
```
❌ [SAMPLE_SERVICE] Request TIMEOUT to AUTH_SERVICE
URL: http://127.0.0.1:8000/api/auth/profile/
Timeout: 5s
```

## Structured Logging (For Production)

In addition to print statements, structured logs are written with this format:

```
INFO [S2S REQUEST] Calling auth_service | method=GET | url=http://127.0.0.1:8000/api/auth/profile/ | has_user_token=True | has_service_auth=True

INFO [S2S RESPONSE] ✅ Success from auth_service | method=GET | url=http://127.0.0.1:8000/api/auth/profile/ | status=200

INFO [S2S AUTH] ✅ Service authenticated | service=sample_service | path=/api/auth/profile/ | ip=127.0.0.1

WARNING [S2S AUTH] Invalid service token | service=sample_service | path=/api/auth/profile/ | ip=127.0.0.1

ERROR [S2S ERROR] Connection failed | method=GET | url=http://127.0.0.1:8000/api/auth/profile/
```

These logs can be:
- Parsed easily by log aggregators (ELK, Splunk, etc.)
- Filtered by level (INFO, WARNING, ERROR)
- Searched by service name, URL, status code, etc.

## Testing the Logging

### Option 1: Run the Test Script
```bash
# Make sure both services are running
python test_service_logging.py
```

This will:
1. Login to auth_service
2. Make service-to-service request (sample → auth)
3. Test health check with service auth
4. Test error cases (invalid token, unauthorized service)

**Watch both service consoles** to see the logging in action!

### Option 2: Manual Testing

#### Test Service-to-Service Call
```bash
# 1. Login first
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"identifier":"user@example.com", "password":"password123"}'

# 2. Use token to make service-to-service request
curl http://localhost:8001/api/services/user-profile/ \
  -H "Authorization: Bearer <access_token>"
```

**Expected logs**:
- sample_service console shows outgoing request
- auth_service console shows incoming request with service auth
- auth_service console shows profile request from service
- sample_service console shows response received

#### Test Direct Service Authentication
```bash
curl http://localhost:8001/api/health/ \
  -H "X-Service-Token: auth-service-secret-token-2024" \
  -H "X-Service-Name: auth_service"
```

**Expected logs**:
- sample_service console shows incoming request
- sample_service console shows service authenticated

#### Test Error Cases
```bash
# Invalid token
curl http://localhost:8001/api/health/ \
  -H "X-Service-Token: WRONG-TOKEN" \
  -H "X-Service-Name: auth_service"

# Unauthorized service
curl http://localhost:8001/api/health/ \
  -H "X-Service-Token: some-token" \
  -H "X-Service-Name: unknown_service"
```

## Log Filtering

### View Only Service-to-Service Logs
Since all service logs are prefixed with `[S2S]` or service names, you can filter:

```bash
# In production, filter by pattern
grep "S2S" service.log
grep "SAMPLE_SERVICE" service.log
grep "AUTH_SERVICE" service.log
```

### Log Levels
- **INFO**: Successful operations, normal flow
- **WARNING**: Authentication failures, invalid tokens
- **ERROR**: Connection failures, HTTP errors, timeouts

## Files Modified

### Auth Service
- `auth_service/common/middleware/service_auth.py` - Incoming request logging
- `auth_service/apps/users/views/profile.py` - View-level logging

### Sample Service
- `sample_service/common/middleware/service_auth.py` - Incoming request logging
- `sample_service/services/clients.py` - Outgoing request logging
- `sample_service/services/views.py` - View-level logging

## Production Considerations

1. **Disable print statements** in production (replace with structured logs only)
2. **Set log level to WARNING or ERROR** for less verbose output
3. **Use log aggregation** (CloudWatch, ELK, Datadog) for centralized logging
4. **Add request IDs** for tracing requests across services
5. **Monitor ERROR logs** with alerts
6. **Sanitize sensitive data** (never log full tokens or passwords)

## Summary

You now have:
- ✅ **Console visibility** with print statements showing real-time service communication
- ✅ **Structured logging** for production use with proper log levels
- ✅ **Complete coverage** of all service-to-service communication paths
- ✅ **Error tracking** with detailed error messages
- ✅ **Easy debugging** with clear, formatted output

Run the services and watch the console to see exactly how services communicate!

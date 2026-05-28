# Production-Ready JWT Authentication Setup

## 🔐 Complete Security Implementation

This authentication service implements enterprise-grade JWT authentication with comprehensive security features.

---

## ✨ Features Implemented

### 1. **Custom Claims in JWT Tokens**

- ✅ `user_id` - Unique user identifier (UUID)
- ✅ `username` - User's username
- ✅ `email` - User's email address
- ✅ `full_name` - User's full name
- ✅ `is_staff` - Staff status flag
- ✅ `jti` - JWT ID for blacklist tracking
- ✅ `exp` - Expiration timestamp
- ✅ `iat` - Issued at timestamp

### 2. **Blacklist System**

- ✅ Access token blacklist checking (immediate revocation)
- ✅ Refresh token blacklist checking (prevents token refresh)
- ✅ Automatic blacklist check on every request
- ✅ Database-backed persistent blacklist

### 3. **Token Rotation**

- ✅ One-time use refresh tokens
- ✅ Automatic rotation tracking
- ✅ Prevention of refresh token reuse
- ✅ Detection of replay attacks

### 4. **Claim Validation**

- ✅ Username consistency check
- ✅ Email consistency check
- ✅ User active status validation
- ✅ Fresh claims on every refresh

### 5. **Security Measures**

- ✅ RS256 asymmetric encryption
- ✅ Private/Public key infrastructure
- ✅ Token expiration (15 min access, 7 day refresh)
- ✅ Stateful refresh token tracking
- ✅ Logout revokes both access and refresh tokens

---

## 📁 Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     JWT Authentication Flow                  │
└─────────────────────────────────────────────────────────────┘

1. LOGIN/REGISTER
   ┌──────┐     credentials    ┌──────┐
   │Client│ ──────────────────> │ View │
   └──────┘                     └──────┘
                                    │
                                    v
                            ┌──────────────┐
                            │TokenService  │
                            │.issue_tokens()│
                            └──────────────┘
                                    │
                                    v
                        ┌──────────────────────┐
                        │get_tokens_for_user() │
                        │ (custom claims)      │
                        └──────────────────────┘
                                    │
                                    v
                        ┌──────────────────────┐
                        │ Access + Refresh     │
                        │ (with username,      │
                        │  email, full_name)   │
                        └──────────────────────┘

2. AUTHENTICATED REQUESTS
   ┌──────┐  Bearer {access}  ┌──────────────────────┐
   │Client│ ─────────────────> │CustomJWTAuth         │
   └──────┘                    │                      │
                               │ ✓ Signature valid?   │
                               │ ✓ Not expired?       │
                               │ ✓ Not blacklisted?   │
                               │ ✓ User active?       │
                               │ ✓ Claims current?    │
                               └──────────────────────┘
                                        │
                                        v
                               ✅ Request Allowed

3. TOKEN REFRESH
   ┌──────┐    {refresh}      ┌──────────────────────┐
   │Client│ ─────────────────> │TokenService          │
   └──────┘                    │.refresh_tokens()     │
                               │                      │
                               │ 1. Validate token    │
                               │ 2. Check blacklist   │
                               │ 3. Check used status │
                               │ 4. Mark as used      │
                               │ 5. Get fresh user    │
                               │ 6. Issue new tokens  │
                               └──────────────────────┘
                                        │
                                        v
                        New Access + Refresh (fresh claims)

4. LOGOUT
   ┌──────┐  {refresh+access}  ┌─────────────────────┐
   │Client│ ──────────────────> │TokenService.logout()│
   └──────┘                     │                     │
                                │ 1. Blacklist refresh│
                                │ 2. Blacklist access │
                                │ 3. Mark inactive    │
                                └─────────────────────┘
                                        │
                                        v
                                ✅ Both tokens revoked
```

---

## 🔧 Implementation Files

### 1. **Custom Token Serializer**

**File**: `apps/users/serializers/custom_token.py`

```python
# Generates tokens with custom claims
get_tokens_for_user(user)
# Returns: {'access': str, 'refresh': str}
```

**Purpose**: Adds username, email, full_name to JWT payload

### 2. **Token Service**

**File**: `apps/users/services/token_service.py`

**Methods**:

- `issue_tokens(user)` - Create initial tokens at login/register
- `refresh_tokens(refresh_str)` - Rotate tokens with one-time use
- `logout(refresh, access)` - Revoke both tokens
- `validate_token(token_str)` - Manual validation
- `blacklist_token(token_str)` - Admin blacklist

**Key Logic**:

```python
# ✅ Validates user is active
# ✅ Checks blacklist on refresh
# ✅ Enforces one-time refresh token use
# ✅ Gets fresh user data on refresh
# ✅ Blacklists both tokens on logout
```

### 3. **Custom Authentication**

**File**: `common/authentication/jwt.py`

**Class**: `CustomJWTAuthentication`

**Automatic Checks on Every Request**:

1. Token signature valid (RS256)
2. Token not expired
3. Token JTI not blacklisted ✨
4. User account active ✨
5. Username in token = current username ✨
6. Email in token = current email ✨

**Utilities**:

- `decode_token(token)` - Extract all claims
- `is_token_blacklisted(jti)` - Check blacklist status

### 4. **Settings Configuration**

**File**: `auth_service/settings/base.py`

```python
SIMPLE_JWT = {
    "ALGORITHM": "RS256",
    "SIGNING_KEY": PRIVATE_KEY,
    "VERIFYING_KEY": PUBLIC_KEY,
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "TOKEN_OBTAIN_SERIALIZER": "apps.users.serializers.custom_token.CustomTokenObtainPairSerializer",
}

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "common.authentication.jwt.CustomJWTAuthentication",
    ),
}
```

---

## 🧪 Testing Guide

### Test 1: Login and Get Tokens

```bash
# POST /api/users/login/
curl -X POST http://localhost:8000/api/users/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'

# Response:
{
  "message": "Login successful",
  "tokens": {
    "access": "eyJ0eXAiOiJKV1...",
    "refresh": "eyJ0eXAiOiJKV1..."
  },
  "user": {
    "id": "uuid...",
    "email": "user@example.com",
    "username": "johndoe",
    "full_name": "John Doe"
  }
}
```

### Test 2: Decode Token and Verify Claims

```python
from common.authentication.jwt import decode_token

claims = decode_token(access_token)
print(claims)

# Output:
{
    'user_id': 'uuid...',
    'username': 'johndoe',     # ✅ Custom claim
    'email': 'user@example.com', # ✅ Custom claim
    'full_name': 'John Doe',   # ✅ Custom claim
    'is_staff': False,         # ✅ Custom claim
    'exp': 1737748800,
    'iat': 1737747900,
    'jti': 'abc123...',
    'token_type': 'access'
}
```

### Test 3: Access Protected Endpoint

```bash
# GET /api/users/test/
curl -X GET http://localhost:8000/api/users/test/ \
  -H "Authorization: Bearer {access_token}"

# Response (if valid):
{
  "message": "Access granted! Token is valid and not blacklisted.",
  "user": {...}
}

# Response (if blacklisted):
{
  "detail": "Token has been revoked"
}
```

### Test 4: Refresh Tokens

```bash
# POST /api/users/refresh/
curl -X POST http://localhost:8000/api/users/refresh/ \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "eyJ0eXAiOiJKV1..."
  }'

# Response:
{
  "access": "eyJ0eXAiOiJKV1...",  # New access token
  "refresh": "eyJ0eXAiOiJKV1..."  # New refresh token
}

# Old refresh token is now INVALID (one-time use)
```

### Test 5: Logout (Blacklist Tokens)

```bash
# POST /api/users/logout/
curl -X POST http://localhost:8000/api/users/logout/ \
  -H "Authorization: Bearer {access_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "eyJ0eXAiOiJKV1..."
  }'

# Response:
{
  "message": "Logout successful - all tokens revoked"
}

# Both tokens are now blacklisted
# Any request with these tokens will fail
```

### Test 6: Verify Blacklist Works

```bash
# Try using the blacklisted access token
curl -X GET http://localhost:8000/api/users/test/ \
  -H "Authorization: Bearer {blacklisted_access_token}"

# Response:
{
  "detail": "Token has been revoked"
}
```

---

## 🛡️ Security Features Explained

### 1. **Access Token Blacklist**

**Problem**: JWTs are stateless - once issued, they're valid until expiration

**Solution**:

- Every request checks if token's `jti` is in blacklist
- Logout immediately blacklists access token
- Provides instant revocation capability

**Implementation**:

```python
# In CustomJWTAuthentication.authenticate()
if BlacklistedToken.objects.filter(jti=jti).exists():
    raise InvalidToken('Token has been revoked')
```

### 2. **Refresh Token Rotation**

**Problem**: Stolen refresh tokens can generate infinite access tokens

**Solution**:

- Each refresh token can only be used ONCE
- After use, it's marked inactive
- Reuse attempts are detected as replay attacks

**Implementation**:

```python
# In TokenService.refresh_tokens()
if not RefreshTokenRecord.objects.filter(jti=jti, is_active=True).exists():
    raise TokenError("Refresh token already used - possible replay attack")
```

### 3. **Claim Validation**

**Problem**: User data might change after token issue (username/email update)

**Solution**:

- On every request, verify token claims match database
- Forces re-login if critical data changed
- Prevents stale token usage

**Implementation**:

```python
# In CustomJWTAuthentication.get_user()
if user.username != validated_token['username']:
    raise InvalidToken('Token claims are outdated - please login again')
```

### 4. **Fresh Claims on Refresh**

**Problem**: Refresh might carry outdated user information

**Solution**:

- Always fetch latest user data from database
- Regenerate claims from fresh data
- New tokens have current information

**Implementation**:

```python
# In TokenService.refresh_tokens()
user = User.objects.get(id=user_id)  # Fresh from DB
tokens = get_tokens_for_user(user)   # New claims
```

---

## 📊 Database Schema

### BlacklistedToken Model

```python
{
    'id': UUID,
    'jti': str (unique),       # JWT ID to blacklist
    'created_at': datetime     # When blacklisted
}
```

### RefreshTokenRecord Model

```python
{
    'jti': str (unique),       # Refresh token's JTI
    'user_id': UUID,           # Owner
    'is_active': bool,         # False after use
    'created_at': datetime
}
```

---

## 🚀 Production Checklist

- ✅ RS256 asymmetric encryption enabled
- ✅ Private key stored securely (not in code)
- ✅ Public key for verification only
- ✅ Token expiration configured (15 min / 7 days)
- ✅ Blacklist system active
- ✅ Refresh token rotation enforced
- ✅ Custom claims included
- ✅ Claim validation on every request
- ✅ User active status checked
- ✅ Logout revokes both tokens
- ✅ Database indexes on `jti` fields (for performance)

---

## 🔑 Key Differences from Basic JWT

| Feature          | Basic JWT            | This Implementation                  |
| ---------------- | -------------------- | ------------------------------------ |
| Claims           | user_id only         | username, email, full_name, is_staff |
| Blacklist        | ❌ None              | ✅ Both access & refresh             |
| Refresh reuse    | ✅ Unlimited         | ❌ One-time only                     |
| Claim validation | ❌ No check          | ✅ Validates on every request        |
| Logout           | ❌ Client-side only  | ✅ Server-side revocation            |
| User changes     | ❌ Stale tokens work | ✅ Forces re-login                   |
| Security         | Basic                | Enterprise-grade                     |

---

## 🎯 Usage Examples

### In Django Views

```python
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from common.authentication.jwt import decode_token

class MyProtectedView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Access user directly
        username = request.user.username
        email = request.user.email

        # Or decode token for additional info
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        token = auth_header.split(' ')[1]
        claims = decode_token(token)

        return Response({
            'username': claims['username'],
            'full_name': claims['full_name']
        })
```

### Manual Token Validation

```python
from apps.users.services.token_service import TokenService

try:
    claims = TokenService.validate_token(access_token, 'access')
    print(f"Valid token for: {claims['username']}")
except TokenError as e:
    print(f"Invalid token: {e}")
```

### Admin Operations

```python
# Manually blacklist a token
TokenService.blacklist_token(suspicious_token)

# Check if blacklisted
from common.authentication.jwt import is_token_blacklisted
if is_token_blacklisted(token_jti):
    print("This token is revoked")
```

---

## 📝 Notes

1. **Token Lifespan**: Access tokens expire in 15 minutes, refresh in 7 days
2. **Performance**: Blacklist checks use database queries - ensure indexes exist
3. **Scalability**: Consider Redis for blacklist in high-traffic scenarios
4. **Monitoring**: Log all token operations for security auditing
5. **Key Rotation**: Implement periodic private key rotation for max security

---

## 🐛 Troubleshooting

### "Token has been revoked"

- Token was blacklisted (logout or manual blacklist)
- Solution: Get new tokens via login

### "Token claims are outdated"

- User's username or email changed since token issue
- Solution: Login again with new credentials

### "Refresh token already used"

- Trying to reuse a refresh token
- Possible replay attack detected
- Solution: Login again

### "User account is disabled"

- User's `is_active` flag is False
- Solution: Contact admin to reactivate account

---

## 🎓 Learning Resources

- [JWT.io](https://jwt.io/) - Decode and inspect tokens
- [RFC 7519](https://tools.ietf.org/html/rfc7519) - JWT specification
- [OWASP JWT Cheatsheet](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html)
- SimpleJWT Docs: [django-rest-framework-simplejwt](https://django-rest-framework-simplejwt.readthedocs.io/)

---

**Status**: ✅ Production-Ready  
**Last Updated**: January 24, 2026  
**Version**: 2.0

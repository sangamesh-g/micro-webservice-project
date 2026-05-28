# JWT (JSON Web Token) Setup Guide

## 🔑 Key Generation

### Generate RSA Key Pair

Run these commands in Command Prompt (not PowerShell):

```bash
openssl genrsa -out private.pem 2048
openssl rsa -in private.pem -pubout -out public.pem
```

This creates:

- `private.pem` - Private key (used to sign tokens)
- `public.pem` - Public key (used to verify tokens)

---

## 🔐 Storing Keys in Environment Variables

### Format for `.env` File

```env
JWT_PRIVATE_KEY="-----BEGIN RSA PRIVATE KEY-----\nMIIEpAIBAAKCAQ...\n-----END RSA PRIVATE KEY-----"
JWT_PUBLIC_KEY="-----BEGIN PUBLIC KEY-----\nMIIBIjANBgkq...\n-----END PUBLIC KEY-----"
```

**Note:** Replace newlines with `\n` when storing in environment variables.

---

## ⚙️ JWT Configuration

### Using RS256 (Asymmetric - Recommended)

**In `settings/base.py`:**

```python
from pathlib import Path

# Read key files
PRIVATE_KEY = (Path(__file__).resolve().parent.parent / 'keys' / 'private.pem').read_text()
PUBLIC_KEY = (Path(__file__).resolve().parent.parent / 'keys' / 'public.pem').read_text()

SIMPLE_JWT = {
    "ALGORITHM": "RS256",
    "SIGNING_KEY": PRIVATE_KEY,
    "VERIFYING_KEY": PUBLIC_KEY,

    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),

    "AUTH_HEADER_TYPES": ("Bearer",),
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",
}
```

**How it works:**

```
Private key signs → Token created
Public key verifies → Token validated
```

---

### Using HS256 (Symmetric - Alternative)

If you don't generate RSA keys, you can use HS256 with Django's `SECRET_KEY`:

```python
SIMPLE_JWT = {
    "ALGORITHM": "HS256",
    "SIGNING_KEY": settings.SECRET_KEY,

    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
}
```

**How it works:**

```
SIGNATURE = HMAC_SHA256(
  header.payload,
  SECRET_KEY
)
```

---

## 🔒 HS256 vs RS256

| Feature      | HS256                      | RS256                           |
| ------------ | -------------------------- | ------------------------------- |
| Key Type     | Symmetric (one key)        | Asymmetric (key pair)           |
| Signing      | Same key signs & verifies  | Private key signs               |
| Verification | Same key signs & verifies  | Public key verifies             |
| Use Case     | Single server              | Microservices                   |
| Security     | Both keys must stay secret | Only private key must be secret |

**HS256:** One key does everything  
**RS256:** Private key signs, public key verifies

---

## 🛡️ Secret Key Requirements (HS256)

If using HS256, your `SECRET_KEY` must meet these requirements:

| Property          | Why                    |
| ----------------- | ---------------------- |
| Random            | Prevent guessing       |
| Long (≥ 32 bytes) | Match SHA-256 strength |
| Unpredictable     | Avoid brute-force      |
| Private           | Never shared publicly  |

### Generate Secure Secret Key

```bash
openssl rand -base64 32
```

**Output:**

```
wP3K8vQ9mN2pL7xR5tY1zA6bC4dE8fG0hJ9kM1nO2pQ=
```

Use this as your `SECRET_KEY` in Django settings.

---

## 🔄 JWT Authentication Flow

### Step 1: User Logs In

**Request:**

```http
POST /api/auth/login/
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "secret"
}
```

### Step 2: Django Authenticates User

```python
# In LoginView
def post(self, request):
    # 1. Validate credentials
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    # 2. Get authenticated user
    user = serializer.validated_data['user']

    # 3. Generate tokens
    tokens = TokenService.issue_tokens(user)

    return Response({
        "access": tokens['access'],
        "refresh": tokens['refresh']
    })
```

### Step 3: Token Generation

```python
# TokenService.issue_tokens()
from rest_framework_simplejwt.tokens import RefreshToken

def issue_tokens(user):
    # Create refresh token
    refresh = RefreshToken.for_user(user)

    # Add custom claims
    refresh['username'] = user.username
    refresh['email'] = user.email
    refresh['full_name'] = user.full_name
    refresh['is_staff'] = user.is_staff

    # Generate access token from refresh
    access = refresh.access_token

    return {
        'access': str(access),
        'refresh': str(refresh)
    }
```

### Step 4: Client Receives Tokens

**Response:**

```json
{
  "message": "Login successful",
  "tokens": {
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  },
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "username": "johndoe"
  }
}
```

### Step 5: Making Authenticated Requests

**Request:**

```http
GET /api/users/profile/
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...
```

### Step 6: Token Verification

```python
# CustomJWTAuthentication.authenticate()
def authenticate(self, request):
    # 1. Extract token from header
    token = self.get_token_from_header(request)

    # 2. Decode and validate
    validated_token = jwt.decode(
        token,
        PUBLIC_KEY,
        algorithms=['RS256']
    )

    # 3. Check blacklist
    if is_token_blacklisted(validated_token['jti']):
        raise InvalidToken('Token has been blacklisted')

    # 4. Get user from token
    user = User.objects.get(id=validated_token['user_id'])

    # 5. Validate claims
    if user.username != validated_token['username']:
        raise InvalidToken('Token claims are outdated')

    return (user, validated_token)
```

---

## 🎯 JWT Structure

### Complete Token Anatomy

```
eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoiMTIzIiwiZXhwIjoxNzAwMDAwMDAwfQ.SflKxwRJ...
└────────── Header ──────────┘ └────────────── Payload ──────────────┘ └─── Signature ───┘
```

### 1. Header (Base64URL encoded)

```json
{
  "alg": "RS256",
  "typ": "JWT"
}
```

**Purpose:** Describes how the token is signed

### 2. Payload (Base64URL encoded)

```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "johndoe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "is_staff": false,
  "exp": 1700000000,
  "iat": 1699990000,
  "jti": "abc123-unique-token-id"
}
```

**Purpose:** Contains the actual data (claims)

**⚠️ Important:** Payload is NOT encrypted, only Base64 encoded. Anyone can decode it. Don't put sensitive data here.

### 3. Signature

```
SIGN(
  base64UrlEncode(header) + "." + base64UrlEncode(payload),
  PRIVATE_KEY
)
```

**Purpose:** Proves the token hasn't been tampered with

---

## 🔍 Token Validation Process

```
1. Split token into 3 parts (header, payload, signature)
   ↓
2. Decode header and payload (Base64URL)
   ↓
3. Verify signature using PUBLIC_KEY
   ✅ Valid: Token was signed by our PRIVATE_KEY
   ❌ Invalid: Token was tampered with
   ↓
4. Check expiration (exp claim)
   ✅ Valid: Current time < exp
   ❌ Invalid: Token expired
   ↓
5. Check blacklist (jti claim)
   ✅ Valid: JTI not in blacklist
   ❌ Invalid: Token was revoked
   ↓
6. Validate custom claims (username, email)
   ✅ Valid: Claims match current user data
   ❌ Invalid: User data changed
   ↓
7. Return user object
```

---

## 📝 Token Claims Explained

| Claim        | Type    | Description          | Example                   |
| ------------ | ------- | -------------------- | ------------------------- |
| `user_id`    | UUID    | User identifier      | `"550e8400..."`           |
| `username`   | String  | User's username      | `"johndoe"`               |
| `email`      | String  | User's email         | `"john@example.com"`      |
| `full_name`  | String  | User's full name     | `"John Doe"`              |
| `is_staff`   | Boolean | Staff status         | `false`                   |
| `exp`        | Integer | Expiration timestamp | `1700000000`              |
| `iat`        | Integer | Issued at timestamp  | `1699990000`              |
| `jti`        | String  | JWT ID (unique)      | `"abc123..."`             |
| `token_type` | String  | Type of token        | `"access"` or `"refresh"` |

---

## 🚀 Token Lifecycle

```
┌─────────────┐
│   Login     │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Issue Tokens│ ← Generate access + refresh
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ Use Access  │ ← Make API requests
│   Token     │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Token      │ ← After 15 minutes
│  Expires    │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Refresh   │ ← Use refresh token
│   Tokens    │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ New Access  │ ← Get new access token
│   Token     │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Logout    │ ← Blacklist both tokens
└─────────────┘
```

---

## 🔒 Security Best Practices

### ✅ Do:

- Use RS256 for microservices
- Store private keys securely (environment variables, AWS Secrets Manager)
- Set appropriate token lifetimes (15 min access, 7 days refresh)
- Implement token blacklisting
- Validate claims on every request
- Use HTTPS in production
- Rotate refresh tokens on use

### ❌ Don't:

- Put sensitive data in payload
- Share private keys
- Use weak SECRET_KEY (for HS256)
- Store tokens in localStorage (use httpOnly cookies or secure storage)
- Ignore token expiration
- Skip signature verification

---

## 🧪 Testing JWT Locally

### Decode Token (Python)

```python
import jwt
from auth_service.settings.base import PUBLIC_KEY

token = "eyJ0eXAiOiJKV1QiLCJhbGc..."
decoded = jwt.decode(token, PUBLIC_KEY, algorithms=['RS256'])
print(decoded)
```

### Online Debugger

Visit [jwt.io](https://jwt.io) and paste your token to see header/payload.

**⚠️ Warning:** Don't paste production tokens on public websites!

---

## 📚 Resources

- [JWT.io - Token Debugger](https://jwt.io)
- [SimpleJWT Documentation](https://django-rest-framework-simplejwt.readthedocs.io/)
- [RFC 7519 - JWT Standard](https://tools.ietf.org/html/rfc7519)

---

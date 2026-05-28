# API Endpoints Reference - JWT Authentication

## Base URL

```
http://localhost:8000/api/users/
```

---

## 🔐 Authentication Endpoints

### 1. Register

**POST** `/api/users/register/`

**Request Body:**

```json
{
  "email": "user@example.com",
  "username": "johndoe",
  "password": "securePassword123",
  "full_name": "John Doe"
}
```

**Response (201):**

```json
{
  "message": "Registration successful",
  "tokens": {
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  },
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "username": "johndoe",
    "full_name": "John Doe"
  }
}
```

**Custom Claims in Token:**

- ✅ `username`: "johndoe"
- ✅ `email`: "user@example.com"
- ✅ `full_name`: "John Doe"
- ✅ `is_staff`: false

---

### 2. Login

**POST** `/api/users/login/`

**Request Body:**

```json
{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

**Response (200):**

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
    "username": "johndoe",
    "full_name": "John Doe"
  }
}
```

**Error (401):**

```json
{
  "detail": "Invalid credentials"
}
```

---

### 3. Refresh Token

**POST** `/api/users/refresh/`

**Request Body:**

```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response (200):**

```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Important Notes:**

- ✅ Old refresh token becomes **INVALID** (one-time use)
- ✅ New tokens contain **fresh claims** from database
- ✅ Username/email changes are reflected in new tokens
- ❌ Reusing old refresh token = **Error**

**Errors:**

```json
// If token already used
{
  "detail": "Refresh token already used or invalid - possible replay attack"
}

// If token blacklisted
{
  "detail": "Token has been revoked - please login again"
}

// If user inactive
{
  "detail": "User account is disabled"
}
```

---

### 4. Logout

**POST** `/api/users/logout/`

**Headers:**

```
Authorization: Bearer {access_token}
```

**Request Body:**

```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response (200):**

```json
{
  "message": "Logout successful - all tokens revoked"
}
```

**What Happens:**

1. ✅ Refresh token blacklisted
2. ✅ Access token blacklisted (immediate revocation)
3. ✅ Refresh token marked inactive in rotation table
4. ❌ Both tokens become permanently invalid

**After Logout:**

- Any request with these tokens → `401 Token has been revoked`
- Must login again to get new tokens

---

### 5. Protected Endpoint (Test)

**GET** `/api/users/test/`

**Headers:**

```
Authorization: Bearer {access_token}
```

**Response (200):**

```json
{
  "message": "Access granted! Token is valid and not blacklisted.",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "full_name": "John Doe"
  },
  "token_info": "This endpoint proves your access token works"
}
```

**Error (401):**

```json
// If token blacklisted
{
  "detail": "Token has been revoked"
}

// If token expired
{
  "detail": "Token has expired"
}

// If claims outdated
{
  "detail": "Token claims are outdated - please login again"
}

// If user inactive
{
  "detail": "User account is disabled"
}
```

---

## 🔄 Complete Authentication Flow

### Initial Login

```bash
# 1. Login
curl -X POST http://localhost:8000/api/users/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'

# Save the tokens from response
ACCESS_TOKEN="eyJ0eXAi..."
REFRESH_TOKEN="eyJ0eXAi..."
```

### Using Access Token

```bash
# 2. Access protected endpoint
curl -X GET http://localhost:8000/api/users/test/ \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

### Refreshing Tokens

```bash
# 3. When access token expires (after 15 minutes)
curl -X POST http://localhost:8000/api/users/refresh/ \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "'$REFRESH_TOKEN'"
  }'

# Get new tokens from response
NEW_ACCESS_TOKEN="eyJ0eXAi..."
NEW_REFRESH_TOKEN="eyJ0eXAi..."

# Old tokens are now invalid!
```

### Logging Out

```bash
# 4. Logout and blacklist all tokens
curl -X POST http://localhost:8000/api/users/logout/ \
  -H "Authorization: Bearer $NEW_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "'$NEW_REFRESH_TOKEN'"
  }'

# All tokens are now permanently revoked
```

---

## 🧪 Testing Scenarios

### Scenario 1: Normal Flow

```bash
# Login → Get tokens
# Use access token → Success
# Access expires → Refresh
# Use new access token → Success
# Logout → Tokens revoked
```

### Scenario 2: Token Reuse Prevention

```bash
# Login → Get tokens
# Refresh tokens → Get new tokens
# Try to use OLD refresh token → ❌ Error
# Try to use NEW refresh token → ✅ Success (one time only)
```

### Scenario 3: Blacklist Verification

```bash
# Login → Get tokens
# Logout → Blacklist tokens
# Try to use access token → ❌ "Token has been revoked"
# Try to refresh → ❌ "Token has been revoked"
# Must login again
```

### Scenario 4: Claim Validation

```bash
# Login → Get tokens (with username "john")
# Admin changes username to "john_doe" in database
# Use old access token → ❌ "Token claims are outdated"
# Refresh tokens → ✅ New tokens with updated username
```

### Scenario 5: Inactive User

```bash
# Login → Get tokens
# Admin sets user.is_active = False
# Use access token → ❌ "User account is disabled"
# Refresh tokens → ❌ "User account is disabled"
```

---

## 🔍 Token Structure

### Decoded Access Token

```json
{
  "token_type": "access",
  "exp": 1737748800, // Expires in 15 minutes
  "iat": 1737747900, // Issued at timestamp
  "jti": "abc123def456", // Unique token ID
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "johndoe", // ✅ Custom claim
  "email": "user@example.com", // ✅ Custom claim
  "full_name": "John Doe", // ✅ Custom claim
  "is_staff": false // ✅ Custom claim
}
```

### Decoded Refresh Token

```json
{
  "token_type": "refresh",
  "exp": 1738352700, // Expires in 7 days
  "iat": 1737747900,
  "jti": "xyz789ghi012",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "johndoe", // ✅ Custom claim
  "email": "user@example.com", // ✅ Custom claim
  "full_name": "John Doe", // ✅ Custom claim
  "is_staff": false // ✅ Custom claim
}
```

---

## ⚡ Quick Tips

### Store Tokens Securely

```javascript
// ✅ GOOD: HttpOnly cookie (server-side)
// ✅ GOOD: Secure localStorage with XSS protection
// ❌ BAD: Regular cookie (vulnerable to XSS)
// ❌ BAD: Plain localStorage without protection
```

### Handle Token Expiration

```javascript
// Frontend pseudo-code
async function apiCall() {
  try {
    return await fetch(url, {
      headers: { Authorization: `Bearer ${accessToken}` },
    });
  } catch (error) {
    if (error.status === 401) {
      // Try to refresh
      const newTokens = await refresh(refreshToken);
      // Retry with new access token
      return await fetch(url, {
        headers: { Authorization: `Bearer ${newTokens.access}` },
      });
    }
  }
}
```

### Automatic Token Refresh

```javascript
// Check expiration before request
const tokenExp = decodeToken(accessToken).exp;
const now = Date.now() / 1000;

if (tokenExp - now < 60) {
  // Less than 1 minute left
  const newTokens = await refresh(refreshToken);
  // Update stored tokens
  accessToken = newTokens.access;
  refreshToken = newTokens.refresh;
}
```

---

## 🚨 Common Errors

| Error                        | Cause                     | Solution                     |
| ---------------------------- | ------------------------- | ---------------------------- |
| `Token has expired`          | Access token > 15 min old | Use refresh token            |
| `Token has been revoked`     | Token was blacklisted     | Login again                  |
| `Refresh token already used` | Reusing old refresh token | Use the latest refresh token |
| `Token claims are outdated`  | Username/email changed    | Login again                  |
| `User account is disabled`   | User inactive             | Contact admin                |
| `Invalid credentials`        | Wrong email/password      | Check credentials            |

---

## 📱 Client Implementation Example

### JavaScript/React

```javascript
// auth.js
class AuthService {
  async login(email, password) {
    const response = await fetch("/api/users/login/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });

    const data = await response.json();

    // Store tokens securely
    localStorage.setItem("accessToken", data.tokens.access);
    localStorage.setItem("refreshToken", data.tokens.refresh);

    return data;
  }

  async refresh() {
    const refreshToken = localStorage.getItem("refreshToken");

    const response = await fetch("/api/users/refresh/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh: refreshToken }),
    });

    const data = await response.json();

    // Update tokens
    localStorage.setItem("accessToken", data.access);
    localStorage.setItem("refreshToken", data.refresh);

    return data;
  }

  async logout() {
    const accessToken = localStorage.getItem("accessToken");
    const refreshToken = localStorage.getItem("refreshToken");

    await fetch("/api/users/logout/", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${accessToken}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ refresh: refreshToken }),
    });

    // Clear local storage
    localStorage.removeItem("accessToken");
    localStorage.removeItem("refreshToken");
  }

  getAccessToken() {
    return localStorage.getItem("accessToken");
  }
}

export default new AuthService();
```

---

**Documentation Version**: 2.0  
**Last Updated**: January 24, 2026  
**Status**: ✅ Production Ready

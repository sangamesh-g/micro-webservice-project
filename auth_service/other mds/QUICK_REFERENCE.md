# JWT Authentication - Quick Reference Card

## 🎯 What You Have Now

✅ **Custom JWT with username field** (+ email, full_name, is_staff)  
✅ **Blacklist system** for both access and refresh tokens  
✅ **Token rotation** with one-time use enforcement  
✅ **Claim validation** on every request  
✅ **Production-ready** security implementation

---

## 📦 Key Components

| Component       | File                           | Purpose                           |
| --------------- | ------------------------------ | --------------------------------- |
| Token Generator | `serializers/custom_token.py`  | Creates tokens with custom claims |
| Token Service   | `services/token_service.py`    | Core token lifecycle management   |
| Authentication  | `common/authentication/jwt.py` | Validates tokens on every request |
| Settings        | `settings/base.py`             | JWT configuration                 |

---

## 🔑 Token Claims

```json
{
  "user_id": "uuid",
  "username": "johndoe",      ← Your new field
  "email": "john@example.com",
  "full_name": "John Doe",
  "is_staff": false,
  "jti": "unique-token-id",
  "exp": 1737748800,
  "iat": 1737747900
}
```

---

## 🔄 Token Flow

### Login/Register

```python
tokens = TokenService.issue_tokens(user)
# Returns: {'access': '...', 'refresh': '...'}
# ✅ Includes username in token claims
```

### Use Token

```bash
curl -H "Authorization: Bearer {access}" /api/endpoint/
# ✅ Automatic checks: signature, expiration, blacklist, user active, claims valid
```

### Refresh Tokens

```python
new_tokens = TokenService.refresh_tokens(refresh_token)
# ✅ Old refresh token → INVALID (one-time use)
# ✅ New tokens have fresh claims from database
```

### Logout

```python
TokenService.logout(refresh_token, access_token)
# ✅ Both tokens blacklisted immediately
```

---

## ✅ What Gets Checked Automatically

Every request validates:

1. ✅ Token signature (RS256)
2. ✅ Token not expired
3. ✅ Token JTI not blacklisted
4. ✅ User account is active
5. ✅ Username in token = current username
6. ✅ Email in token = current email

---

## 🛡️ Security Features

| Feature                 | Status    | Benefit                             |
| ----------------------- | --------- | ----------------------------------- |
| Custom claims           | ✅ Active | Username, email, full_name included |
| Access token blacklist  | ✅ Active | Immediate revocation on logout      |
| Refresh token blacklist | ✅ Active | Prevents future token generation    |
| Token rotation          | ✅ Active | One-time use refresh tokens         |
| Claim validation        | ✅ Active | Forces re-login on user changes     |
| User active check       | ✅ Active | Blocks disabled accounts            |
| RS256 encryption        | ✅ Active | Asymmetric key security             |

---

## 📝 Common Operations

### Get user from token

```python
# In views with IsAuthenticated permission
username = request.user.username
email = request.user.email
full_name = request.user.full_name
```

### Decode token manually

```python
from common.authentication.jwt import decode_token

claims = decode_token(access_token)
username = claims['username']
```

### Check if blacklisted

```python
from common.authentication.jwt import is_token_blacklisted

if is_token_blacklisted(token_jti):
    # Token is revoked
```

### Validate token

```python
from apps.users.services.token_service import TokenService

try:
    claims = TokenService.validate_token(token_str, 'access')
except TokenError:
    # Invalid token
```

---

## 🧪 Quick Test

```bash
# Terminal 1: Start server
cd auth_service
python manage.py runserver

# Terminal 2: Test JWT
python manage.py shell < test_jwt_auth.py

# Expected: ✅ ALL TESTS PASSED
```

---

## 📚 Documentation Files

- `PRODUCTION_JWT_SETUP.md` - Complete guide
- `API_REFERENCE.md` - API endpoints
- `IMPLEMENTATION_SUMMARY.md` - What was implemented
- `test_jwt_auth.py` - Test suite

---

## ⚡ API Endpoints

| Endpoint               | Method | Purpose               |
| ---------------------- | ------ | --------------------- |
| `/api/users/register/` | POST   | Register + get tokens |
| `/api/users/login/`    | POST   | Login + get tokens    |
| `/api/users/refresh/`  | POST   | Refresh tokens        |
| `/api/users/logout/`   | POST   | Revoke all tokens     |
| `/api/users/test/`     | GET    | Test authentication   |

---

## 🎯 Key Differences from Basic JWT

| Feature       | Before            | Now                                           |
| ------------- | ----------------- | --------------------------------------------- |
| Claims        | user_id only      | user_id, username, email, full_name, is_staff |
| Blacklist     | ❌ None           | ✅ Both tokens                                |
| Refresh reuse | Unlimited         | One-time only                                 |
| Claim check   | ❌ Never          | ✅ Every request                              |
| Logout        | Client-side       | Server-side revocation                        |
| User changes  | Stale tokens work | Forced re-login                               |

---

## 🚨 Error Messages

| Message                      | Meaning               | Action        |
| ---------------------------- | --------------------- | ------------- |
| "Token has expired"          | Access token > 15 min | Refresh       |
| "Token has been revoked"     | Blacklisted           | Login again   |
| "Refresh token already used" | Reuse attempt         | Login again   |
| "Token claims are outdated"  | User data changed     | Login again   |
| "User account is disabled"   | Inactive user         | Contact admin |

---

## 💡 Tips

1. **Store tokens securely** - Use HttpOnly cookies or secure storage
2. **Handle expiration** - Auto-refresh before access token expires
3. **Logout properly** - Always send both tokens to logout endpoint
4. **Monitor blacklist** - Add database indexes on `jti` for performance
5. **Log operations** - Track token issues, refreshes, and revocations

---

## 🎓 Remember

```python
# ✅ GOOD: Token service handles everything
tokens = TokenService.issue_tokens(user)

# ❌ BAD: Don't create tokens manually
token = RefreshToken.for_user(user)  # Missing custom claims!

# ✅ GOOD: Use helper to decode
claims = decode_token(token)

# ❌ BAD: Don't decode without validation
decoded = jwt.decode(token, verify=False)  # Unsafe!
```

---

**Status**: ✅ **Production Ready**  
**Version**: 2.0  
**Date**: January 24, 2026

---

## 🎉 You're All Set!

Your JWT authentication includes:

- ✅ Username field in tokens
- ✅ Comprehensive blacklist system
- ✅ Secure token rotation
- ✅ Production-grade security

**No additional setup needed - it just works!** 🚀

# Development Notes & Reference

## 🔧 Django Settings Configuration

### Production Settings Error

```bash
CommandError: You must set settings.ALLOWED_HOSTS if DEBUG is False.
```

**Solution:**

```python
os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings.production"
)
```

In `production.py`, set `DEBUG = False` and configure `ALLOWED_HOSTS`.

**What this does:**

- `"config.settings.production"` → Django uses production settings
- Controls DEBUG, ALLOWED_HOSTS, database, security, etc.

---

## 🏗️ Microservices Architecture

### Auth Service Responsibilities

#### ✅ **Auth Service OWNS:**

- User model
- Authentication
- Authorization
- Tokens
- Sessions
- Permissions
- Inter-service identity verification

#### ❌ **Auth Service MUST NOT OWN:**

- Business logic
- Courses
- Blogs
- Payments
- Workspaces
- Domain-specific features

---

## 📁 Project Structure

### Recommended Structure

```
auth_service/
│
├── apps/
│   └── users/
│       ├── models/
│       │   ├── user.py
│       │   ├── role.py
│       │   └── permission.py
│       ├── serializers/
│       │   ├── login.py
│       │   ├── register.py
│       │   └── user.py
│       ├── views/
│       │   ├── auth.py
│       │   └── profile.py
│       ├── services/
│       │   ├── token_service.py
│       │   └── auth_service.py
│       ├── urls.py
│       └── admin.py
│
├── common/
│   ├── authentication/
│   │   └── jwt.py
│   ├── permissions/
│   │   └── service_permission.py
│   ├── exceptions.py
│   └── responses.py
│
├── settings/
│   ├── base.py
│   ├── dev.py
│   └── prod.py
│
└── manage.py
```

---

## 🔍 Django Model Import Behavior

### Single File Structure

```
user/
├── models.py
```

Django internally does:

```python
import user.models
```

### Directory Structure

```
user/
├── models/
│   ├── __init__.py
│   ├── user.py
│   └── role.py
```

Means: `import user/models/__init__.py`

Django internally does:

```python
import user.models
```

---

## 🔐 JWT Authentication Overview

### What is JWT?

JWT (JSON Web Token) is a compact, stateless, cryptographically signed token format used to securely transmit claims between parties, most commonly for authentication and authorization in distributed systems.

**Key Benefits:**

- ✅ Stateless authentication
- ✅ Horizontal scaling (no shared session store)
- ✅ Service-to-service auth in microservices

**Core Concept:**

> A JWT is a self-contained proof that "someone authenticated, at some time, with these attributes, and the issuer vouches for it."

---

## 🎯 JWT Structure

A JWT has 3 Base64URL-encoded parts, joined by dots:

```
header.payload.signature
```

### 1. Header

Describes how the token is signed:

```json
{
  "alg": "RS256",
  "typ": "JWT"
}
```

### 2. Payload

This is not encrypted — only signed:

```json
{
  "user_id": "c2b1a3f4-9c1d-4b78-b9d1-abc123",
  "email": "user@example.com",
  "is_staff": false,
  "exp": 1700000000,
  "iat": 1699990000
}
```

### 3. Signature

This is what makes JWT trustworthy:

```
SIGN(
  base64(header) + "." + base64(payload),
  secret_or_private_key
)
```

---

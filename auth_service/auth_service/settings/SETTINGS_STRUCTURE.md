# Django Settings Structure Explanation

## 📁 Why Separate Settings Files?

We deleted the single `settings.py` and created multiple environment-specific settings files to separate configuration by environment.

### Structure Overview

```
settings/
├── __init__.py
├── base.py         → Common settings (shared by all environments)
├── local.py        → Development settings
└── production.py   → Production settings
```

**Benefits:**

- ✅ Clean and organized
- ✅ Secure (no hardcoded secrets in production)
- ✅ Production-ready
- ✅ Docker and microservices friendly

---

## 🔧 Settings Files Explained

### `base.py` - Common Settings

Contains settings shared across all environments:

- Installed apps
- Middleware
- Authentication backends
- JWT configuration
- Database configuration templates
- Static/media files configuration

### `local.py` - Development Settings

Development-specific overrides:

- `DEBUG = True`
- Simple SECRET_KEY
- SQLite database
- Console email backend
- Permissive CORS settings

### `production.py` - Production Settings

Production-specific overrides:

- `DEBUG = False`
- SECRET_KEY from environment variable
- PostgreSQL/MySQL database
- SMTP email backend
- Strict CORS settings
- Security headers
- HTTPS enforcement

---

## 🔑 SECRET_KEY Explanation

### In Development (`local.py`)

```python
SECRET_KEY = 'any-dummy-random-string-for-development'
```

**Characteristics:**

- ❌ Does NOT need to be secure
- ❌ NOT used in production
- ✅ Only for local development

**Used for:**

- Sessions
- Cookies
- Hashing in local dev

### In Production (`production.py`)

```python
SECRET_KEY = os.environ.get('SECRET_KEY')
```

**Characteristics:**

- ❌ **Never hardcode**
- ✅ **Load from environment variable**
- ✅ Must be cryptographically secure
- ✅ Must be kept secret

**Generate secure key:**

```bash
python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
```

---

## 🚀 Using Different Settings

### Development

```bash
# Uses local.py (default in manage.py)
python manage.py runserver
```

Or explicitly:

```bash
python manage.py runserver --settings=auth_service.settings.local
```

### Production

```bash
# Set environment variable
export DJANGO_SETTINGS_MODULE=auth_service.settings.production

# Then run
python manage.py runserver
```

Or use with gunicorn:

```bash
gunicorn auth_service.wsgi:application --env DJANGO_SETTINGS_MODULE=auth_service.settings.production
```

---

## 🔒 Security Best Practices

### ✅ Do:

- Keep sensitive data in environment variables
- Use strong SECRET_KEY in production
- Set `DEBUG = False` in production
- Configure `ALLOWED_HOSTS` properly
- Use separate databases for dev/prod
- Enable security headers in production

### ❌ Don't:

- Hardcode secrets in settings files
- Commit `.env` files to git
- Use DEBUG=True in production
- Use weak SECRET_KEY in production
- Share the same database between environments

---

## 📦 Environment Variables

### Example `.env` file (Production)

```env
DJANGO_SETTINGS_MODULE=auth_service.settings.production
SECRET_KEY=your-super-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DB_NAME=auth_db
DB_USER=auth_user
DB_PASSWORD=secure-password
DB_HOST=localhost
DB_PORT=5432

# JWT Keys
JWT_PRIVATE_KEY=-----BEGIN RSA PRIVATE KEY-----\n...\n-----END RSA PRIVATE KEY-----
JWT_PUBLIC_KEY=-----BEGIN PUBLIC KEY-----\n...\n-----END PUBLIC KEY-----
```

---

## 🐳 Docker Integration

### Dockerfile

```dockerfile
ENV DJANGO_SETTINGS_MODULE=auth_service.settings.production
ENV SECRET_KEY=${SECRET_KEY}
ENV DEBUG=False
```

### docker-compose.yml

```yaml
services:
  web:
    environment:
      - DJANGO_SETTINGS_MODULE=auth_service.settings.production
      - SECRET_KEY=${SECRET_KEY}
      - DEBUG=False
```

---

## 📝 Summary

| Aspect           | Development            | Production       |
| ---------------- | ---------------------- | ---------------- |
| Settings File    | `local.py`             | `production.py`  |
| DEBUG            | `True`                 | `False`          |
| SECRET_KEY       | Hardcoded (any string) | From environment |
| Database         | SQLite                 | PostgreSQL/MySQL |
| Email            | Console                | SMTP             |
| CORS             | Permissive             | Restrictive      |
| Security Headers | Disabled               | Enabled          |

---

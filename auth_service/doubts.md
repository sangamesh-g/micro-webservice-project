<pre>CommandError: You must set settings.ALLOWED_HOSTS if DEBUG is False.
=>os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "config.settings.production"
)(also in production.py,debug=False)
"config.settings.production" → Django uses production settings
Controls DEBUG, ALLOWED_HOSTS, database, security, etc.
</pre>

#### ***Auth Service owns:***
User model
Authentication
Authorization
Tokens
Sessions
Permissions
Inter-service identity verification
#### ***Auth Service must NOT own:***
Business logic
Courses
Blogs
Payments
Workspaces
etc...
<br>
<br>
<pre>
auth_service/
│
├── apps/
│   └── user/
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
</pre>
<br>
<pre>user/
├── models.py
django internally does this
import user.models
</pre>
<br><pre>
user/
├── models/
│   ├── __init__.py
│   ├── user.py
│   └── role.py
means : import user/models/__init__.py
django internally does this
import user.models
</pre>
<br>

#### ***JWT Authentication***

JWT is a compact, stateless, cryptographically signed token format used to securely transmit claims between parties, most commonly for authentication and authorization in distributed systems.
-Stateless authentication
-Horizontal scaling (no shared session store)
-Service-to-service auth in microservices
At its core:
A JWT is a self-contained proof that “someone authenticated, at some time, with these attributes, and the issuer vouches for it.”

A JWT has 3 Base64URL-encoded parts, joined by dots:=>"header.payload.signature"

# **Header**
<pre>

Describes how the token is signed.

{
  "alg": "HS256",#RS256
  "typ": "JWT"
}
</pre>

# **Payload**
<pre>

This is not encrypted — only signed.
{
  "user_id": "c2b1a3f4-9c1d-4b78-b9d1-abc123",
  "email": "user@example.com",
  "is_staff": false,
  "exp": 1700000000,
  "iat": 1699990000
}
</pre>

# **Signature**
<pre>

This is what makes JWT trustworthy.
SIGN(
  base64(header) + "." + base64(payload),
  secret_or_private_key
)
</pre>



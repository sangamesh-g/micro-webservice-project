# Understanding the Request Object

## What is `request`?

`request` is an object that contains **everything about the incoming HTTP request**. Every time someone makes an API call to your server, Django creates a `request` object with all the details.

Think of it like a delivery package - it contains the sender's info, what they're asking for, and what they sent you.

## What Does It Store?

### 1. Request Data

```python
request.data          # Body data (JSON, form data)
request.query_params  # URL parameters (?name=value)
```

**Example:**

```
POST /api/auth/login/
Body: {"email": "user@test.com", "password": "pass123"}

request.data = {"email": "user@test.com", "password": "pass123"}
```

### 2. Headers

```python
request.headers       # All HTTP headers
request.META          # Server/request metadata (includes headers)
```

**Example:**

```
Authorization: Bearer abc123
Content-Type: application/json

request.headers['Authorization'] = 'Bearer abc123'
request.META['HTTP_AUTHORIZATION'] = 'Bearer abc123'
```

### 3. User Information

```python
request.user          # Authenticated user object (after authentication)
request.auth          # Token payload (for JWT: decoded token data)
```

**Example:**

```python
# After JWT authentication
request.user          # User instance (email, id, username, etc.)
request.auth          # {'user_id': '123', 'jti': 'abc', 'exp': 1234567890}
```

### 4. Request Details

```python
request.method        # GET, POST, PUT, DELETE, etc.
request.path          # /api/auth/login/
request.get_host()    # localhost:8000 or example.com
```

### 5. Client Information

```python
request.META['REMOTE_ADDR']        # Client IP address
request.META['HTTP_USER_AGENT']    # Browser/app info
request.META['HTTP_REFERER']       # Previous page URL
```

## Common Use Cases

### Getting Client IP

```python
def get_client_ip(request):
    # Check if behind proxy
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]
    return request.META.get('REMOTE_ADDR')
```

### Getting Request Body Data

```python
def post(self, request):
    email = request.data.get('email')
    password = request.data.get('password')
    device_info = request.data.get('device_info', {})
```

### Getting Authenticated User

```python
def get(self, request):
    user = request.user  # Current logged-in user
    sessions = UserSession.objects.filter(user=user)
```

### Getting Token Data

```python
def post(self, request):
    # Access JWT token claims
    current_jti = request.auth.get('jti')  # Token ID
    user_id = request.auth.get('user_id')  # User ID from token
```

### Getting Headers

```python
def post(self, request):
    auth_header = request.headers.get('Authorization')
    content_type = request.headers.get('Content-Type')
```

## How Authentication Populates `request.user` and `request.auth`

**Before authentication:**

```python
request.user = AnonymousUser()  # Not logged in
request.auth = None
```

**After JWT authentication:**

```python
# Our CustomJWTAuthentication runs automatically
# It decodes the JWT token and sets:

request.user = User.objects.get(id=token['user_id'])  # Actual user
request.auth = {                                       # Token payload
    'user_id': '123',
    'jti': 'abc-xyz',
    'email': 'user@test.com',
    'exp': 1234567890
}
```

## Middleware and Request

### How Middleware Adds Data to Request

Middleware runs **before** your view and can modify the request object:

```python
# In middleware
class CustomMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Add custom data to request
        request.custom_data = "something"
        request.processing_time = time.time()

        response = self.get_response(request)
        return response
```

**What middleware can add:**

- `request.session` - Django session data (see below)
- `request.user` - Set by AuthenticationMiddleware
- Custom attributes - Any data middleware wants to attach

### Django Sessions vs Our JWT Sessions

**Django's Built-in Session (Cookie-Based):**

```python
# Django automatically adds this via SessionMiddleware
request.session  # Dictionary-like object

# What it stores:
request.session['cart_items'] = [1, 2, 3]
request.session['last_page'] = '/products/'
request.session.session_key  # Session ID (stored in cookie)

# How it works:
# 1. Client sends cookie: sessionid=abc123xyz
# 2. Django loads session data from database/cache
# 3. Available as request.session in your view
# 4. Django knows "this is a returning user"
```

**Our JWT Session (Token-Based):**

```python
# Our custom session tracking (NOT Django sessions)
UserSession.objects.filter(user=request.user)

# What it stores:
# - Device info (phone, laptop)
# - Login time
# - Token JTI
# - NOT stored in request by default
```

### Key Difference

```
Django Session (request.session):
┌─────────────────────────────────────┐
│ Browser sends cookie                │
│ → sessionid=abc123                  │
│                                     │
│ Django SessionMiddleware:           │
│ → Looks up session in DB/cache      │
│ → Loads data into request.session   │
│ → You access: request.session[key]  │
│                                     │
│ Used for: Shopping carts, temp data │
└─────────────────────────────────────┘

Our JWT Session (UserSession model):
┌─────────────────────────────────────┐
│ Client sends JWT token              │
│ → Authorization: Bearer eyJ...      │
│                                     │
│ CustomJWTAuthentication:            │
│ → Decodes token                     │
│ → Sets request.user                 │
│ → Sets request.auth (token payload) │
│                                     │
│ View manually queries:              │
│ → UserSession.filter(user=user)     │
│                                     │
│ Used for: Device tracking, logins   │
└─────────────────────────────────────┘
```

### Does Request Store Session ID?

**For Django Sessions: YES**

```python
# If SessionMiddleware is enabled
request.session.session_key  # Returns: 'abc123xyz...'
request.COOKIES.get('sessionid')  # Same session ID from cookie

# Django knows user is "known" by:
# 1. Reading sessionid cookie from request
# 2. Loading session data from DB
# 3. Session data might include user_id
```

**For Our JWT Sessions: NO**

```python
# JWT tokens are stateless - no session ID in request
request.auth  # Contains token payload, including 'jti'
request.auth['jti']  # This is like a session ID (token ID)

# We know user is "known" by:
# 1. Reading Authorization header
# 2. Validating JWT token signature
# 3. Token contains user_id in payload
# 4. No server-side session lookup needed
```

### What Request Stores From Middleware

```python
# Standard Django middleware adds:
request.session      # From SessionMiddleware (if enabled)
request.user         # From AuthenticationMiddleware
request.META         # Server variables (IP, headers, etc.)
request.COOKIES      # All cookies sent by browser

# Our custom middleware could add:
request.request_id   # Unique request tracking ID
request.start_time   # For performance monitoring
request.client_info  # Parsed user agent data

# Example:
def my_view(request):
    # Access middleware data
    session_id = request.session.session_key  # Django session
    user = request.user  # Current user (from JWT or session)
    ip = request.META['REMOTE_ADDR']  # Client IP
```

## How to Modify Request

### Adding Custom Attributes

```python
# In middleware or view
request.custom_session_id = some_session_id
request.device_info = device_data

# Use later
def another_function(request):
    session_id = request.custom_session_id  # Access custom attribute
```

### You CANNOT Modify (Read-Only)

```python
# These are set by Django/DRF
request.method     # Can't change GET to POST
request.path       # Can't change URL
request.META       # Can read but shouldn't modify
```

## Request Flow Example

```
1. Client sends:
   POST /api/auth/login/
   Headers: Content-Type: application/json
   Body: {"email": "user@test.com", "password": "pass"}

2. Django creates request object:
   request.method = "POST"
   request.path = "/api/auth/login/"
   request.data = {"email": "user@test.com", "password": "pass"}
   request.user = AnonymousUser()  # Not authenticated yet

3. View receives request:
   def post(self, request):
       email = request.data.get('email')
       # Use the data...

4. For authenticated endpoints:
   GET /api/auth/sessions/
   Headers: Authorization: Bearer <token>

   → CustomJWTAuthentication decodes token
   → Sets request.user = User instance
   → Sets request.auth = token payload

   def get(self, request):
       user = request.user  # Already authenticated!
```

## Quick Reference

| What You Need  | How to Get It                             |
| -------------- | ----------------------------------------- |
| POST/PUT data  | `request.data.get('field')`               |
| URL parameters | `request.query_params.get('param')`       |
| Current user   | `request.user`                            |
| Token data     | `request.auth`                            |
| Client IP      | `request.META['REMOTE_ADDR']`             |
| HTTP method    | `request.method`                          |
| Headers        | `request.headers['Header-Name']`          |
| User agent     | `request.META['HTTP_USER_AGENT']`         |
| Request path   | `request.path`                            |
| Django session | `request.session` (if middleware enabled) |
| Session ID     | `request.session.session_key`             |
| Cookies        | `request.COOKIES.get('name')`             |

## Django Session Example (If Enabled)

```python
# Django SessionMiddleware stores data between requests
def cart_view(request):
    # Store data in session
    request.session['cart'] = [1, 2, 3]
    request.session['user_name'] = 'John'

    # Session ID (stored in cookie)
    session_id = request.session.session_key
    # Returns: 'abc123xyz...' (sent as sessionid cookie)

    # Django knows returning user by:
    # 1. Client sends: Cookie: sessionid=abc123xyz
    # 2. SessionMiddleware loads session from DB
    # 3. Data available in request.session
```

**Why We Don't Use Django Sessions:**

- We use JWT (stateless tokens)
- No server-side session storage needed
- Each request is independent
- Token carries all needed information

## Important Notes

1. **request is read-only** - You can read data but shouldn't modify the original request
2. **request.user requires authentication** - Use `@IsAuthenticated` or it'll be `AnonymousUser`
3. **request.data vs request.POST** - Use `request.data` (works for JSON, forms, etc.)
4. **request.auth is DRF-specific** - Only available after authentication runs
5. **request is passed automatically** - Django gives it to every view function
6. **request.session is optional** - Only available if SessionMiddleware is enabled
7. **Middleware populates request** - Data available depends on enabled middleware

## In Our Session Code

```python
def login(self, request):
    # Get login credentials
    email = request.data.get('email')
    device_info = request.data.get('device_info')

    # Get client IP for session tracking
    ip = get_client_ip(request)

    # Create session with request info
    session = create_user_session(
        user=user,
        refresh_token_jti=refresh['jti'],
        device_info=device_info,
        request=request  # Pass whole request
    )

# Inside create_user_session:
def create_user_session(user, refresh_token_jti, device_info, request):
    # Extract IP from request
    ip_address = get_client_ip(request) if request else None

    # Could also extract:
    user_agent = request.META.get('HTTP_USER_AGENT') if request else None
```

That's it! The `request` object is just a container holding everything about the incoming HTTP request.

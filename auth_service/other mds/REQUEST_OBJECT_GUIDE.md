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

## How to Modify Request

### Adding Custom Attributes
```python
# In middleware or view
request.session_id = some_session_id
request.device_info = device_data

# Use later
def another_function(request):
    session_id = request.session_id  # Access custom attribute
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

| What You Need | How to Get It |
|---------------|---------------|
| POST/PUT data | `request.data.get('field')` |
| URL parameters | `request.query_params.get('param')` |
| Current user | `request.user` |
| Token data | `request.auth` |
| Client IP | `request.META['REMOTE_ADDR']` |
| HTTP method | `request.method` |
| Headers | `request.headers['Header-Name']` |
| User agent | `request.META['HTTP_USER_AGENT']` |
| Request path | `request.path` |

## Important Notes

1. **request is read-only** - You can read data but shouldn't modify the original request
2. **request.user requires authentication** - Use `@IsAuthenticated` or it'll be `AnonymousUser`
3. **request.data vs request.POST** - Use `request.data` (works for JSON, forms, etc.)
4. **request.auth is DRF-specific** - Only available after authentication runs
5. **request is passed automatically** - Django gives it to every view function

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

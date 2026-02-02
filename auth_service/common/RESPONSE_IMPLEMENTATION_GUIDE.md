"""
RESPONSE UTILITY IMPLEMENTATION SUMMARY
========================================

This document maps where and how each response utility from common/responses.py
is used throughout the authentication and profile views.

═══════════════════════════════════════════════════════════════════════════════
AUTHENTICATION ENDPOINTS (apps/users/views/auth.py)
═══════════════════════════════════════════════════════════════════════════════

1. LOGIN ENDPOINT: POST /api/auth/login/
   ├─ Endpoint: LoginView.post()
   ├─ FLOW:
   │  ├─ Validate credentials → LoginSerializer.is_valid()
   │  ├─ Generate tokens → login_user(user)
   │  └─ Return response
   ├─ SUCCESS: AuthResponse.login_success(tokens, user_data)
   │  └─ Returns: 200 OK with message + tokens + user info
   ├─ VALIDATION ERROR: APIResponse.validation_error()
   │  └─ Returns: 400 BAD REQUEST with field errors
   └─ SERVER ERROR: handle_exception_response()
      └─ Returns: 500 INTERNAL SERVER ERROR with details

2. REGISTRATION ENDPOINT: POST /api/auth/register/
   ├─ Endpoint: RegisterView.post()
   ├─ FLOW:
   │  ├─ Validate registration data → RegisterSerializer.is_valid()
   │  ├─ Create new user
   │  ├─ Generate tokens → get_tokens_for_user(user)
   │  └─ Return response
   ├─ SUCCESS: AuthResponse.registration_success(tokens, user_data)
   │  └─ Returns: 201 CREATED with message + tokens + user info
   ├─ EMAIL EXISTS: ValidationResponse.email_already_exists()
   │  └─ Returns: 400 BAD REQUEST with email error
   ├─ VALIDATION ERROR: APIResponse.validation_error()
   │  └─ Returns: 400 BAD REQUEST with field errors
   └─ SERVER ERROR: handle_exception_response()
      └─ Returns: 500 INTERNAL SERVER ERROR with details

3. REFRESH TOKEN ENDPOINT: POST /api/auth/refresh/
   ├─ Endpoint: RefreshTokenView.post()
   ├─ FLOW:
   │  ├─ Check refresh token provided
   │  ├─ Validate and refresh → refresh_user_tokens(token)
   │  └─ Return response
   ├─ SUCCESS: AuthResponse.token_refresh_success(tokens)
   │  └─ Returns: 200 OK with new tokens
   ├─ TOKEN REQUIRED: AuthResponse.token_required()
   │  └─ Returns: 401 UNAUTHORIZED with message
   ├─ INVALID TOKEN: AuthResponse.token_invalid()
   │  └─ Returns: 401 UNAUTHORIZED on TokenError or InvalidToken
   └─ SERVER ERROR: handle_exception_response()
      └─ Returns: 500 INTERNAL SERVER ERROR with details

4. LOGOUT ENDPOINT: POST /api/auth/logout/
   ├─ Endpoint: LogoutView.post()
   ├─ FLOW:
   │  ├─ Extract refresh token
   │  ├─ Extract access token from Authorization header
   │  ├─ Blacklist tokens → logout_user(refresh, access)
   │  └─ Return response
   ├─ SUCCESS: AuthResponse.logout_success()
   │  └─ Returns: 200 OK with success message
   ├─ TOKEN REQUIRED: AuthResponse.token_required()
   │  └─ Returns: 401 UNAUTHORIZED
   └─ SERVER ERROR: handle_exception_response()
      └─ Returns: 500 INTERNAL SERVER ERROR with details

═══════════════════════════════════════════════════════════════════════════════
PROFILE ENDPOINTS (apps/users/views/profile.py)
═══════════════════════════════════════════════════════════════════════════════

5. GET PROFILE ENDPOINT: GET /api/profile/
   ├─ Endpoint: UserProfileView.get()
   ├─ Authentication: CustomJWTAuthentication + IsAuthenticated
   ├─ FLOW:
   │  ├─ Retrieve user.profile
   │  ├─ Serialize profile data
   │  └─ Return response
   ├─ SUCCESS: ProfileResponse.profile_retrieval_success(profile_data)
   │  └─ Returns: 200 OK with profile data
   ├─ NOT FOUND: ProfileResponse.profile_not_found()
   │  └─ Returns: 404 NOT FOUND when UserProfile.DoesNotExist
   └─ SERVER ERROR: handle_exception_response()
      └─ Returns: 500 INTERNAL SERVER ERROR with details

6. CREATE PROFILE ENDPOINT: POST /api/profile/
   ├─ Endpoint: UserProfileView.post()
   ├─ Authentication: CustomJWTAuthentication + IsAuthenticated
   ├─ FLOW:
   │  ├─ Check if profile already exists
   │  ├─ Validate profile data → UserProfileCreateUpdateSerializer.is_valid()
   │  ├─ Create profile linked to user
   │  └─ Return response
   ├─ SUCCESS: ProfileResponse.profile_creation_success(profile_data)
   │  └─ Returns: 201 CREATED with profile data
   ├─ ALREADY EXISTS: ProfileResponse.profile_already_exists()
   │  └─ Returns: 400 BAD REQUEST when profile already exists
   ├─ VALIDATION ERROR: APIResponse.validation_error()
   │  └─ Returns: 400 BAD REQUEST with field errors
   └─ SERVER ERROR: handle_exception_response()
      └─ Returns: 500 INTERNAL SERVER ERROR with details

7. UPDATE PROFILE ENDPOINT: PUT /api/profile/
   ├─ Endpoint: UserProfileView.put()
   ├─ Authentication: CustomJWTAuthentication + IsAuthenticated
   ├─ FLOW:
   │  ├─ Get or create profile for user
   │  ├─ Validate partial update data (partial=True)
   │  ├─ Update profile fields
   │  └─ Return response
   ├─ SUCCESS: ProfileResponse.profile_update_success(profile_data)
   │  └─ Returns: 200 OK with updated profile data
   ├─ VALIDATION ERROR: APIResponse.validation_error()
   │  └─ Returns: 400 BAD REQUEST with field errors
   └─ SERVER ERROR: handle_exception_response()
      └─ Returns: 500 INTERNAL SERVER ERROR with details

═══════════════════════════════════════════════════════════════════════════════
RESPONSE UTILITIES REFERENCE
═══════════════════════════════════════════════════════════════════════════════

CLASS: APIResponse
──────────────────
├─ success(message, data, status_code, meta)
│  └─ Generic successful response with optional metadata
├─ error(message, errors, status_code, error_code)
│  └─ Generic error response with error details
├─ validation_error(message, errors)
│  └─ 400 BAD REQUEST - Validation failures
├─ authentication_error(message)
│  └─ 401 UNAUTHORIZED - Auth failures
├─ permission_error(message)
│  └─ 403 FORBIDDEN - Permission denied
├─ not_found_error(message)
│  └─ 404 NOT FOUND - Resource not found
├─ server_error(message, error_details)
│  └─ 500 INTERNAL SERVER ERROR - Unexpected failures
└─ paginated_success(message, data, page, page_size, total_count, total_pages)
   └─ Successful response with pagination metadata

CLASS: AuthResponse
───────────────────
├─ login_success(tokens, user_data)
│  └─ 200 OK - Successful login
├─ registration_success(tokens, user_data)
│  └─ 201 CREATED - Successful registration
├─ token_refresh_success(tokens)
│  └─ 200 OK - Token successfully refreshed
├─ logout_success(message)
│  └─ 200 OK - Successful logout
├─ invalid_credentials()
│  └─ 401 UNAUTHORIZED - Wrong email/password
├─ account_disabled()
│  └─ 401 UNAUTHORIZED - User account is disabled
├─ token_invalid()
│  └─ 401 UNAUTHORIZED - Invalid or expired token
├─ token_blacklisted()
│  └─ 401 UNAUTHORIZED - Token has been revoked
└─ token_required()
   └─ 401 UNAUTHORIZED - Refresh token is required

CLASS: ProfileResponse
──────────────────────
├─ profile_retrieval_success(profile_data)
│  └─ 200 OK - Profile retrieved successfully
├─ profile_creation_success(profile_data)
│  └─ 201 CREATED - Profile created successfully
├─ profile_update_success(profile_data)
│  └─ 200 OK - Profile updated successfully
├─ profile_not_found()
│  └─ 404 NOT FOUND - Profile doesn't exist
└─ profile_already_exists()
   └─ 400 BAD REQUEST - Profile already exists

CLASS: ValidationResponse
──────────────────────────
├─ email_already_exists()
│  └─ 400 BAD REQUEST - Email already registered
├─ password_mismatch()
│  └─ 400 BAD REQUEST - Passwords don't match
├─ weak_password(errors)
│  └─ 400 BAD REQUEST - Password doesn't meet requirements
└─ required_field(field_name)
   └─ 400 BAD REQUEST - Required field is missing

FUNCTION: handle_exception_response(exception, context)
────────────────────────────────────────────────────────
└─ 500 INTERNAL SERVER ERROR - Unexpected exceptions with logging

═══════════════════════════════════════════════════════════════════════════════
RESPONSE JSON STRUCTURE
═══════════════════════════════════════════════════════════════════════════════

SUCCESS RESPONSE:
{
    "success": true,
    "message": "Operation successful",
    "data": { ... },
    "meta": { ... }  // Optional
}

ERROR RESPONSE:
{
    "success": false,
    "message": "Error description",
    "errors": { ... },  // Optional
    "error_code": "ERROR_CODE"  // Optional
}

AUTHENTICATION SUCCESS RESPONSE:
{
    "success": true,
    "message": "Login successful",
    "data": {
        "tokens": {
            "access": "eyJ0eXAi...",
            "refresh": "eyJ0eXAi..."
        },
        "user": {
            "id": "1",
            "email": "user@example.com",
            "username": "user",
            "full_name": "John Doe",
            "is_staff": false
        }
    }
}

PROFILE SUCCESS RESPONSE:
{
    "success": true,
    "message": "Profile retrieved successfully",
    "data": {
        "id": 1,
        "user_id": 1,
        "bio": "User biography",
        "avatar": "http://...",
        "phone": "+1234567890",
        "location": "New York, NY",
        "website": "https://example.com",
        "created_at": "2026-02-02T10:00:00Z",
        "updated_at": "2026-02-02T10:00:00Z"
    }
}

VALIDATION ERROR RESPONSE:
{
    "success": false,
    "message": "Invalid login credentials",
    "errors": {
        "identifier": ["This field is required"],
        "password": ["This field is required"]
    },
    "error_code": "VALIDATION_ERROR"
}

═══════════════════════════════════════════════════════════════════════════════
IMPLEMENTATION BENEFITS
═══════════════════════════════════════════════════════════════════════════════

1. CONSISTENCY
   - All endpoints return uniform JSON structure
   - Predictable error format for frontend error handling
   - Standardized HTTP status codes

2. MAINTAINABILITY
   - Single source of truth for response formatting
   - Easy to update response structure globally
   - Reduced code duplication across views

3. DEVELOPER EXPERIENCE
   - Clear, self-documenting response methods
   - Type hints for IDE autocomplete
   - Built-in logging for debugging

4. ERROR HANDLING
   - Centralized exception handling
   - Consistent error codes for frontend
   - Detailed logging without exposing internals

5. DOCUMENTATION
   - Comments in each method explain purpose
   - Inline WHERE/WHEN/WHAT documentation
   - Clear error scenarios and handling

═══════════════════════════════════════════════════════════════════════════════
"""

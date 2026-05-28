# Session Management

## What is a Session?

A **session** represents a single login from a specific device. When you log into your account from your phone, that's one session. If you also log in from your laptop, that's another session. Each session tracks:

- **Which device** you're using (phone, laptop, tablet)
- **When** you logged in
- **Where** you logged in from (IP address/location)
- **How long** the session is valid

Think of it like a library card - you can have multiple cards (sessions) to access your account from different devices, and you can cancel any card without affecting the others.

## Why Track Sessions?

**Security**: See all devices currently logged into your account. If you see an unknown device, you can immediately revoke it.

**Control**: Log out from all devices at once if your password was compromised.

**Convenience**: Each device stays logged in separately. Logging out from your phone doesn't log you out from your laptop.

## Why Not Use Django Session Middleware?

Django's built-in session middleware is for **cookie-based sessions** - it stores data on the server between HTTP requests. We don't use it because:

1. **We use JWT tokens** - These are stateless and self-contained. The token itself carries all the information needed.

2. **Different purpose** - Django sessions are for maintaining state between page requests. Our sessions track login instances across devices.

3. **JWT is stateless** - One of JWT's main benefits is that the server doesn't need to store session state. Each request is independent.

4. **Our UserSession model** - This tracks authenticated devices, not HTTP session data. It's a login history/device manager, not a session store.

In short: Django session middleware = temporary data storage. Our session tracking = login device management.

## API Endpoints

### 1. Login with Device Tracking

**POST** `/api/auth/login/`

```json
{
  "identifier": "user@example.com",
  "password": "your_password",
  "device_info": {
    "device_id": "unique-device-identifier",
    "device_name": "My iPhone 15 Pro",
    "device_type": "mobile",
    "os_name": "iOS",
    "os_version": "17.2",
    "browser_name": "Safari",
    "browser_version": "17.2"
  }
}
```

**Response:**

```json
{
  "message": "Login successful",
  "tokens": {
    "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9...",
    "session_id": "550e8400-e29b-41d4-a716-446655440000"
  },
  "user": {
    "id": "user-uuid",
    "email": "user@example.com",
    "username": "username",
    "full_name": "John Doe",
    "is_staff": false
  }
}
```

### 2. Register with Device Tracking

**POST** `/api/auth/register/`

```json
{
  "email": "newuser@example.com",
  "username": "newuser",
  "full_name": "John Doe",
  "password": "secure_password",
  "password_confirm": "secure_password",
  "device_info": {
    "device_id": "unique-device-identifier",
    "device_name": "My MacBook Pro",
    "device_type": "desktop",
    "os_name": "macOS",
    "os_version": "14.2",
    "browser_name": "Chrome",
    "browser_version": "120.0"
  }
}
```

### 3. List All Sessions

**GET** `/api/auth/sessions/`

**Headers:**

```
Authorization: Bearer <access_token>
```

**Response:**

```json
{
  "message": "Sessions retrieved successfully",
  "data": {
    "sessions": [
      {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "device_info": "My iPhone 15 Pro",
        "location": "New York, United States",
        "is_active": true,
        "is_current": true,
        "created_at": "2026-02-04T10:30:00Z",
        "last_activity": "2026-02-04T12:45:00Z"
      },
      {
        "id": "650e8400-e29b-41d4-a716-446655440001",
        "device_info": "Chrome on Windows 11",
        "location": "San Francisco, United States",
        "is_active": true,
        "is_current": false,
        "created_at": "2026-02-03T08:20:00Z",
        "last_activity": "2026-02-03T16:30:00Z"
      }
    ],
    "total": 2
  }
}
```

### 4. Get Session Details

**GET** `/api/auth/sessions/<session_id>/`

**Headers:**

```
Authorization: Bearer <access_token>
```

**Response:**

```json
{
  "message": "Session details retrieved successfully",
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "device_info": "My iPhone 15 Pro",
    "device_type": "mobile",
    "os_name": "iOS",
    "os_version": "17.2",
    "browser_name": "Safari",
    "browser_version": "17.2",
    "ip_address": "192.168.1.100",
    "location": "New York, United States",
    "is_active": true,
    "is_current": true,
    "is_expired": false,
    "created_at": "2026-02-04T10:30:00Z",
    "last_activity": "2026-02-04T12:45:00Z",
    "expires_at": "2026-02-11T10:30:00Z"
  }
}
```

### 5. Revoke a Session

**DELETE** `/api/auth/sessions/<session_id>/revoke/`

**Headers:**

```
Authorization: Bearer <access_token>
```

**Response:**

```json
{
  "message": "Session revoked successfully"
}
```

**Note:** You cannot revoke the current session. Use the logout endpoint instead.

### 6. Revoke All Other Sessions

**POST** `/api/auth/sessions/revoke-all/`

**Headers:**

```
Authorization: Bearer <access_token>
```

**Response:**

```json
{
  "message": "Successfully revoked 3 session(s)",
  "data": {
    "revoked_count": 3
  }
}
```

This is useful for security purposes when you want to log out all other devices.

## Device ID Generation

### Frontend Implementation Examples

#### Web (JavaScript)

```javascript
// Generate a fingerprint using browser characteristics
async function generateDeviceId() {
  const canvas = document.createElement("canvas");
  const gl = canvas.getContext("webgl");

  const fingerprint = {
    userAgent: navigator.userAgent,
    language: navigator.language,
    platform: navigator.platform,
    screenResolution: `${screen.width}x${screen.height}`,
    timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
    webgl: gl ? gl.getParameter(gl.RENDERER) : "none",
  };

  // Hash the fingerprint
  const encoder = new TextEncoder();
  const data = encoder.encode(JSON.stringify(fingerprint));
  const hashBuffer = await crypto.subtle.digest("SHA-256", data);
  const hashArray = Array.from(new Uint8Array(hashBuffer));
  const hashHex = hashArray
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");

  return hashHex;
}

// Usage in login
async function login(email, password) {
  const deviceId = await generateDeviceId();

  const response = await fetch("/api/auth/login/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      identifier: email,
      password: password,
      device_info: {
        device_id: deviceId,
        device_name: navigator.userAgentData?.platform || "Web Browser",
        device_type: /mobile/i.test(navigator.userAgent) ? "mobile" : "desktop",
        os_name: navigator.userAgentData?.platform || "Unknown",
        browser_name: getBrowserName(),
        browser_version: getBrowserVersion(),
      },
    }),
  });

  return response.json();
}
```

#### Mobile (React Native / Expo)

```javascript
import * as Application from "expo-application";
import * as Device from "expo-device";
import { Platform } from "react-native";

async function generateDeviceId() {
  if (Platform.OS === "ios") {
    return await Application.getIosIdForVendorAsync();
  } else if (Platform.OS === "android") {
    return Application.androidId;
  }
  return "unknown-device";
}

async function login(email, password) {
  const deviceId = await generateDeviceId();

  const response = await fetch("/api/auth/login/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      identifier: email,
      password: password,
      device_info: {
        device_id: deviceId,
        device_name: Device.deviceName || `${Device.brand} ${Device.modelName}`,
        device_type: Device.deviceType === 1 ? "mobile" : "tablet",
        os_name: Platform.OS,
        os_version: Platform.Version.toString(),
        browser_name: "App",
        browser_version: Application.nativeApplicationVersion,
      },
    }),
  });

  return response.json();
}
```

## Security Features

### 1. Device ID Hashing

Device IDs are hashed using SHA-256 before storage to prevent exposure of raw device identifiers.

### 2. Session Expiration

Sessions automatically expire based on the refresh token lifetime configured in your settings.

### 3. IP Tracking

Each session tracks the IP address used during login for security auditing.

### 4. Blacklist Integration

When a session is revoked, the associated refresh token is automatically blacklisted.

## Admin Interface

Sessions can be managed through the Django admin interface at `/admin/users/usersession/`:

- View all user sessions
- Filter by active status, device type, creation date
- Search by user email, IP address, device name
- Bulk deactivate sessions
- View detailed device and location information

## How It Works

1. **Login**: You provide email, password, and device info → Server creates a session and returns tokens
2. **Use tokens**: Your device uses the access token to make API requests
3. **View sessions**: Check all devices logged into your account
4. **Revoke**: Remove any device's access instantly
5. **Logout**: Current device's session is ended and token is blacklisted

## Best Practices

1. **Send device info** - Helps identify devices later ("My iPhone" vs "Unknown Device")
2. **Generate unique device_id** - Use browser fingerprinting or device UUID
3. **Show sessions to users** - Let them manage their own security
4. **Add geolocation** - Makes it easier to spot suspicious logins

## Common Questions

**Q: What happens if I don't send device_info?**  
A: A session is still created with minimal info. You'll see "Unknown Device" instead of "My iPhone".

**Q: Can I revoke my current session?**  
A: No, use the logout endpoint. This prevents accidentally locking yourself out.

**Q: Do sessions expire?**  
A: Yes, when the refresh token expires (default: 7 days). You'll need to login again.

**Q: Is my device ID secure?**  
A: Yes, it's hashed (SHA-256) before storage. The raw ID never touches the database.

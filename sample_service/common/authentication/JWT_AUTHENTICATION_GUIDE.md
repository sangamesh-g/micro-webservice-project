# JWT Authentication in Sample Service - Complete Guide

## 🎯 Overview

This service **ONLY VERIFIES** tokens. It does NOT create or sign tokens.

Think of it like this:

- **auth_service** = Bank that issues ID cards (signs tokens with private key)
- **sample_service** = Security guard checking ID cards (verifies with public key)

---

## 🔄 Complete Authentication Flow

### Step 1: Request Arrives

```
Client sends request:
GET /api/test-auth/
Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
```

### Step 2: Django Calls authenticate()

Django REST Framework automatically calls our `ServiceJWTAuthentication.authenticate(request)` method.

```python
def authenticate(self, request):
    # 1. Extract token from header
    token = self.get_token_from_header(request)

    # 2. If no token, allow anonymous access
    if not token:
        return None

    # 3. Verify the token
    validated_token = self.verify_token(token)

    # 4. Extract user info from token
    user = self.get_user_from_token(validated_token)

    # 5. Return user and token
    return (user, validated_token)
```

---

## 🔍 Step-by-Step: What Happens Inside

### Step 1: Extracting Token from Header

```python
def get_token_from_header(self, request):
    # Get Authorization header
    # Example: "Bearer eyJhbGc..."
    auth_header = request.META.get('HTTP_AUTHORIZATION', '')

    if not auth_header:
        return None

    # Split into ["Bearer", "eyJhbGc..."]
    parts = auth_header.split()

    # Check format is correct
    if len(parts) != 2 or parts[0].lower() != 'bearer':
        return None

    # Return just the token part
    return parts[1]
```

**What this does:**

1. Looks for the `Authorization` header
2. Splits "Bearer token" into 2 parts
3. Takes only the token (2nd part)
4. Returns: `eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...`

---

### Step 2: THE MAGIC LINE - Verifying Token

```python
validated_token = self.verify_token(token)
```

This is where ALL the verification happens! Let's break it down:

```python
def verify_token(self, token):
    decoded = jwt.decode(
        token,
        settings.SIMPLE_JWT['VERIFYING_KEY'],  # Public key
        algorithms=[settings.SIMPLE_JWT['ALGORITHM']]  # RS256
    )
    return decoded
```

**This single line `jwt.decode()` does A LOT:**

---

## 🔐 What `jwt.decode()` Does Internally

When you call `jwt.decode(token, public_key, algorithms=['RS256'])`, here's what happens step by step:

### Internal Step 1: Split the Token

JWT tokens have 3 parts separated by dots:

```
eyJhbGc...  .  eyJ1c2VyX2lk...  .  SflKxwRJ...
   ↓              ↓                  ↓
 Header        Payload           Signature
```

**Code does:**

```python
# Inside jwt.decode()
parts = token.split('.')
header = parts[0]
payload = parts[1]
signature = parts[2]
```

---

### Internal Step 2: Decode Header (Base64)

```python
# Inside jwt.decode()
import base64
import json

# Decode the header from Base64
header_decoded = base64.urlsafe_b64decode(header + '==')
header_json = json.loads(header_decoded)

# Result:
# {
#   "alg": "RS256",
#   "typ": "JWT"
# }
```

**What it checks:**

- Is the algorithm RS256?
- Is it a JWT type?

---

### Internal Step 3: Decode Payload (Base64)

```python
# Inside jwt.decode()

# Decode the payload from Base64
payload_decoded = base64.urlsafe_b64decode(payload + '==')
payload_json = json.loads(payload_decoded)

# Result:
# {
#   "user_id": "550e8400-e29b-41d4-a716-446655440000",
#   "username": "johndoe",
#   "email": "john@example.com",
#   "full_name": "John Doe",
#   "is_staff": False,
#   "exp": 1700000000,
#   "iat": 1699990000,
#   "jti": "abc123"
# }
```

**What it extracts:**

- All the user information
- Expiration time (exp)
- Issued at time (iat)

---

### Internal Step 4: Verify Signature (THE CRITICAL PART)

This is the MOST important step - it proves the token is authentic and not tampered with.

```python
# Inside jwt.decode()
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.serialization import load_pem_public_key

# 1. Load the public key
public_key_obj = load_pem_public_key(
    PUBLIC_KEY.encode(),
    backend=default_backend()
)

# 2. Recreate what should have been signed
message = header + '.' + payload  # "eyJhbGc...eyJ1c2VyX2lk..."

# 3. Decode the signature from Base64
signature_bytes = base64.urlsafe_b64decode(signature + '==')

# 4. VERIFY: Check if signature matches
try:
    public_key_obj.verify(
        signature_bytes,          # The signature to verify
        message.encode(),         # The original message
        padding.PKCS1v15(),       # Padding scheme
        hashes.SHA256()           # Hash algorithm
    )
    # If we reach here, signature is VALID!
    print("✅ Signature verified! Token is authentic!")

except Exception:
    # If verification fails, token is FAKE or TAMPERED
    raise InvalidTokenError("❌ Signature verification failed!")
```

**What this does in simple terms:**

1. **Takes the header + payload** (the first two parts of the token)
2. **Applies SHA256 hash** to create a fingerprint
3. **Uses the PUBLIC KEY to decrypt the signature**
4. **Compares** the decrypted signature with the hash
5. **If they match** → Token is authentic! ✅
6. **If they don't match** → Token is fake or tampered! ❌

**Why this works:**

```
auth_service (has PRIVATE KEY):
1. Creates: header + payload
2. Hashes it with SHA256
3. Encrypts hash with PRIVATE KEY = signature
4. Sends: header.payload.signature

sample_service (has PUBLIC KEY):
1. Receives: header.payload.signature
2. Hashes: header + payload (same way)
3. Decrypts signature with PUBLIC KEY
4. Compares: hash vs decrypted signature
5. If match → auth_service definitely signed this!
```

**Magic of Public Key Cryptography:**

- Only **PRIVATE KEY** can create valid signatures
- **PUBLIC KEY** can verify those signatures
- But PUBLIC KEY **CANNOT** create signatures
- So if signature verifies → token came from auth_service!

---

### Internal Step 5: Check Expiration

```python
# Inside jwt.decode()
import time

current_timestamp = time.time()  # Current time: 1700005000
exp_timestamp = payload_json['exp']  # Token expiry: 1700000000

if current_timestamp > exp_timestamp:
    raise ExpiredSignatureError("❌ Token has expired!")
```

**What it checks:**

- Is current time > expiration time?
- If yes → Token expired! ❌
- If no → Token still valid! ✅

---

### Internal Step 6: Return Decoded Payload

```python
# Inside jwt.decode()

# If all checks passed, return the payload
return payload_json
```

**Returns:**

```python
{
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "username": "johndoe",
    "email": "john@example.com",
    "full_name": "John Doe",
    "is_staff": False,
    "exp": 1700000000,
    "iat": 1699990000,
    "jti": "abc123"
}
```

---

## 🎯 Complete Internal Flow Diagram

```
TOKEN VERIFICATION PROCESS
═══════════════════════════════════════════════════════════════

1. Input: "eyJhbGc...eyJ1c2VyX2lk...SflKxwRJ..."
   │
   ├─> Split into 3 parts
   │   ├─> Header:    "eyJhbGc..."
   │   ├─> Payload:   "eyJ1c2VyX2lk..."
   │   └─> Signature: "SflKxwRJ..."
   │
   ├─> Decode Header (Base64)
   │   └─> Get algorithm: "RS256"
   │
   ├─> Decode Payload (Base64)
   │   └─> Get user info: {user_id, username, email...}
   │
   ├─> VERIFY SIGNATURE (CRITICAL!)
   │   ├─> Take: Header + Payload
   │   ├─> Hash with SHA256
   │   ├─> Decrypt signature with PUBLIC KEY
   │   ├─> Compare hash vs decrypted signature
   │   │
   │   ├─> ✅ Match?    → Token is AUTHENTIC!
   │   └─> ❌ No match? → Token is FAKE! (raise error)
   │
   ├─> Check Expiration
   │   ├─> Current time < exp time?
   │   │
   │   ├─> ✅ Yes → Token still valid!
   │   └─> ❌ No  → Token expired! (raise error)
   │
   └─> Return Decoded Payload
       └─> {user_id, username, email, full_name...}
```

---

## 👤 Step 3: Creating User Object

After token is verified, we create a user object:

```python
def get_user_from_token(self, validated_token):
    # Extract user_id from validated token
    user_id = validated_token.get('user_id')

    if not user_id:
        raise AuthenticationFailed('Token does not contain user_id')

    # Create a minimal user object from token claims
    user = type('User', (), {
        'id': validated_token.get('user_id'),
        'username': validated_token.get('username', ''),
        'email': validated_token.get('email', ''),
        'full_name': validated_token.get('full_name', ''),
        'is_staff': validated_token.get('is_staff', False),
        'is_authenticated': True,
        'is_anonymous': False,
    })()

    return user
```

**What this does:**

1. Extracts all user info from token
2. Creates a simple Python object (not saving to database)
3. Sets `is_authenticated = True`
4. Returns the user object

**Why no database?**

- User info is IN THE TOKEN!
- We don't need to query auth_service database
- Token has all the info we need
- This is the beauty of JWT - stateless!

---

## 🔄 Final Step: Return to Django

```python
def authenticate(self, request):
    # ... all the above steps ...

    # Return tuple: (user, validated_token)
    return (user, validated_token)
```

**Django then:**

1. Sets `request.user` = the user object
2. Sets `request.auth` = the validated token payload
3. Allows access to the protected view!

---

## 📝 Complete Example

### Request:

```http
GET /api/test-auth/
Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...
```

### What Happens:

```
1. Extract token from header
   ↓
   token = "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9..."

2. Call jwt.decode(token, public_key, ["RS256"])
   │
   ├─> Split: ["eyJhbGc", "eyJ1c2VyX2lk", "SflKxwRJ"]
   │
   ├─> Decode header: {"alg": "RS256", "typ": "JWT"}
   │
   ├─> Decode payload: {"user_id": "123", "username": "john"...}
   │
   ├─> Verify signature with PUBLIC KEY
   │   ├─> Hash header+payload
   │   ├─> Decrypt signature
   │   ├─> Compare
   │   └─> ✅ Match! Token authentic!
   │
   ├─> Check expiration
   │   └─> ✅ Still valid!
   │
   └─> Return payload: {"user_id": "123", "username": "john"...}

3. Create user object from payload
   ↓
   user = User(id="123", username="john", email="john@example.com")

4. Return (user, payload) to Django
   ↓
   request.user = user object
   request.auth = {"user_id": "123", "username": "john"...}

5. Allow access to view!
```

---

## 🔐 Security: Why This Works

### The Magic of RSA (Public/Private Keys)

```
SIGNING (auth_service - has PRIVATE KEY):
═══════════════════════════════════════════
Message: "Hello"
   ↓
Hash (SHA256): "abc123def..."
   ↓
Encrypt with PRIVATE KEY: "xyz789..."
   ↓
Signature: "xyz789..."


VERIFICATION (sample_service - has PUBLIC KEY):
═══════════════════════════════════════════════
Signature: "xyz789..."
   ↓
Decrypt with PUBLIC KEY: "abc123def..."
   ↓
Hash message: "Hello" → "abc123def..."
   ↓
Compare: "abc123def..." == "abc123def..."
   ↓
✅ MATCH! Message was signed by PRIVATE KEY holder!
```

**Why can't someone fake a token?**

1. **They don't have the PRIVATE KEY**
   - Only auth_service has it
   - It's secret and never shared

2. **They can't create a valid signature**
   - Signature needs PRIVATE KEY
   - PUBLIC KEY can only VERIFY, not CREATE

3. **If they modify the token**
   - Change payload: "user_id: 123" → "user_id: 999"
   - Signature won't match anymore!
   - Verification fails!

4. **If they generate a new signature**
   - They don't have PRIVATE KEY
   - PUBLIC KEY can't create signatures
   - Any fake signature will fail verification

---

## 🎯 Key Takeaways

### 1. **One Line Does Everything**

```python
validated_token = self.verify_token(token)
```

This calls `jwt.decode()` which:

- ✅ Splits the token
- ✅ Decodes header and payload
- ✅ Verifies signature with public key
- ✅ Checks expiration
- ✅ Returns user data

### 2. **No Database Needed**

- User info is IN the token
- Token is cryptographically verified
- We trust the data because signature proves it came from auth_service

### 3. **Stateless Authentication**

- sample_service doesn't store anything
- No sessions, no user database
- Just verify and extract!

### 4. **Security Through Cryptography**

- PUBLIC KEY can only verify, not sign
- Only PRIVATE KEY (in auth_service) can create valid tokens
- Any tampering breaks the signature

---

## 📊 Settings Configuration

### In `settings.py`:

```python
# Public key from auth_service
PUBLIC_KEY = (Path(__file__).parent / 'keys' / 'public.pem').read_text()

SIMPLE_JWT = {
    "ALGORITHM": "RS256",
    "VERIFYING_KEY": PUBLIC_KEY,  # ← Used by jwt.decode()

    # NOTE: No SIGNING_KEY because we don't sign tokens!
}
```

**What this means:**

- We have the PUBLIC KEY (copied from auth_service)
- We use RS256 algorithm
- We can VERIFY but NOT SIGN tokens

---

## 🧪 Testing

### Test 1: Public Endpoint (No Auth)

```bash
curl http://localhost:8001/api/public/
```

**Result:** ✅ Works (no token needed)

### Test 2: Protected Without Token

```bash
curl http://localhost:8001/api/test-auth/
```

**Result:** ❌ 401 Unauthorized

### Test 3: Protected With Valid Token

```bash
curl -H "Authorization: Bearer <token>" http://localhost:8001/api/test-auth/
```

**Result:** ✅ Returns user info

### Test 4: Protected With Invalid Token

```bash
curl -H "Authorization: Bearer fake-token" http://localhost:8001/api/test-auth/
```

**Result:** ❌ 401 Invalid token

---

## 🔄 Comparison: auth_service vs sample_service

| Aspect               | auth_service   | sample_service  |
| -------------------- | -------------- | --------------- |
| **Role**             | Issues tokens  | Verifies tokens |
| **Key**              | PRIVATE KEY    | PUBLIC KEY      |
| **Can Sign?**        | ✅ Yes         | ❌ No           |
| **Can Verify?**      | ✅ Yes         | ✅ Yes          |
| **User Database**    | ✅ Has full DB | ❌ No DB needed |
| **Creates Tokens?**  | ✅ Yes         | ❌ No           |
| **Verifies Tokens?** | ✅ Yes         | ✅ Yes          |

---

## 💡 Summary in Simple English

**Think of it like a passport:**

1. **auth_service** = Government that issues passports
   - Has special stamp (PRIVATE KEY)
   - Creates passport with your info
   - Stamps it with special stamp

2. **sample_service** = Border control checking passport
   - Has stamp verifier (PUBLIC KEY)
   - Reads passport info
   - Checks if stamp is genuine
   - If stamp is valid → lets you in!
   - If stamp is fake → denies entry!

3. **jwt.decode()** = The stamp verification machine
   - Checks if stamp is real
   - Checks if passport expired
   - Reads your information
   - All in ONE function call!

---

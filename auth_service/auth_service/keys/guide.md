 openssl genrsa -out private.pem 2048
 openssl rsa -in private.pem -pubout -out public.pem

run these commands in command prompt(not in powershell)

**jwt**
JWT is not “assigned” or “stored” per user.
A JWT is generated on demand, and it encodes the user’s identity inside itself.

3️⃣ Step-by-step: how a token is created for a user
Step 1: User logs in
*
POST /auth/login/
{
  "email": "user@example.com",
  "password": "secret"
}
*
Step 2: Django authenticates the user
*user = User.objects.get(email=email)
user.check_password(password)
*
At this moment:
Django has a User object
Example:
user.id = UUID("c2b1a3f4-...")

Step 3: JWT payload is constructed
SimpleJWT creates a payload like:
*{
  "token_type": "access",
  "exp": 1700000000,
  "iat": 1699990000,
  "jti": "random-uuid",
  "user_id": "c2b1a3f4-9c1d-4b78-b9d1-abc123"
}
*
Step 4: Payload is signed (RS256)
*signature = sign(
  base64(header) + "." + base64(payload),
  PRIVATE_KEY
)
*
Step 5: Token is returned to client
The server forgets about it immediately.
"No DB write.
No session created."
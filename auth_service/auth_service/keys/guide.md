<pre>
 openssl genrsa -out private.pem 2048
 openssl rsa -in private.pem -pubout -out public.pem
</pre>
run these commands in command prompt(not in powershell)<br>

### H3***jwt***<br>
JWT is not “assigned” or “stored” per user.<br>
A JWT is generated on demand, and it encodes the user’s identity inside itself.<br>

3️⃣ Step-by-step: how a token is created for a user***<br>
##  Step 1: User logs in<br>
<pre>
POST /auth/login/<br>
{
  "email": "user@example.com",<br>
  "password": "secret"<br>
}
</pre>

<br><br>

##  Step 2: Django authenticates the user<br>
<pre>

user = User.objects.get(email=email)
user.check_password(password)
At this moment:
Django has a User object
Example
user.id = UUID("c2b1a3f4-...")

</pre>

##  Step 3: JWT payload is constructed
<pre>
SimpleJWT creates a payload like:<br>
{
  "token_type": "access",
  "exp": 1700000000,
  "iat": 1699990000,
  "jti": "random-uuid",
  "user_id": "c2b1a3f4-9c1d-4b78-b9d1-abc123"
}</pre>

##  Step 4: Payload is signed (RS256)
<pre>
signature = sign(
  base64(header) + "." + base64(payload),
  PRIVATE_KEY
)
</pre>
##  Step 5: Token is returned to client
<pre>
The server forgets about it immediately.
"No DB write.
No session created."
</pre>

<hr>

##### JWT (RS256)

### JWT Structure

<b>JWT = HEADER . PAYLOAD . SIGNATURE</b>
<pre>
Header → metadata (algorithm, key id)
Payload → claims (user + token data)
Signature → cryptographic proof (integrity + issuer)
</pre>

#### JWT Header (Base64URL encoded JSON)

<pre>
{
  "alg": "RS256",
  "typ": "JWT",
  "kid": "key-2026"
}
algo:
RS256 → RSA + SHA-256
HS256 → HMAC + SHA-256
ES256 → ECDSA + SHA-256
<hr>
kid (Key ID):
Identifies which public key should be used for verification.
<hr>
What the Header Does NOT Contain
❌ User ID
❌ Roles
❌ Expiry
❌ Permissions
❌ Secrets
❌ Any business data
<hr>
When does the JWT HEADER change?
The header changes ONLY when signing-related metadata changes.
<hr>
Header CHANGES when:
🔑 Signing key changes (new private/public key)
🔄 Key rotation happens (kid changes)
🔐 Signing algorithm changes (e.g., RS256 → ES256)
🏷️ Key ID (kid) value changes
🧾 Token type changes (rare, typ changes)
<hr>
Header DOES NOT change when
👤 Different user
🔁 Token refreshed
⏱️ New iat / exp
🔓 Same private key used
🔄 Same algorithm
🚪 User logs in again
<hr>
summary:
JWT header contains signing metadata, is readable but immutable, shared across tokens, and used only to guide verification — never authorization.
</pre>
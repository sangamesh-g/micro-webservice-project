<pre>
 openssl genrsa -out private.pem 2048
 openssl rsa -in private.pem -pubout -out public.pem

 <hr>

 JWT_PRIVATE_KEY="-----BEGIN RSA PRIVATE KEY-----\nMIIEpAIBAAKCAQ...\n-----END RSA PRIVATE KEY-----"
JWT_PUBLIC_KEY="-----BEGIN PUBLIC KEY-----\nMIIBIjANBgkq...\n-----END PUBLIC KEY-----"

<b>like this can store in env</b>

<hr>

if didnt generate private key,public key,can use hs256 with SECRET_KEY which is present py default in settings.py.

==> by default ,if SIMPLE_jwt is not written in settings.py,
SIMPLE_JWT = {
    "ALGORITHM": "RS256",
    "SIGNING_KEY": PRIVATE_KEY,
    "VERIFYING_KEY": PUBLIC_KEY,
}

SIMPLE_JWT = {
    "ALGORITHM": "HS256",
    "SIGNING_KEY": settings.SECRET_KEY,
}


signature = HMAC_SHA256(
  header.payload,
  SECRET_KEY
)

<hr>

HS256: one key does everything
RS256: private key signs, public key verifies

from django.conf import settings
from datetime import timedelta

SIMPLE_JWT = {
    # Algorithm
    "ALGORITHM": "HS256",

    # Key used for both signing & verification
    "SIGNING_KEY": settings.SECRET_KEY,

    # Token lifetimes
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=5),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),

    # Claims
    "USER_ID_FIELD": "id",
    "USER_ID_CLAIM": "user_id",

    # Security
    "AUTH_HEADER_TYPES": ("Bearer",),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
}

in HS256 you can use any secret key, but only if it meets strict requirements.
This is why it works, what is allowed, and what will break or be insecure.

HMAC_SHA256(data, secret_key)


<hr>
Property	        Why
Random	            Prevent guessing
Long (≥ 32 bytes)	Match SHA-256 strength
Unpredictable	    Avoid brute-force
Private	            Never shared publicly


openssl rand -base64 32


</pre>
run these commands in command prompt(not in powershell)<br>

### ***jwt***<br>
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

##### JWT (access token and refresh token)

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


#### JWT PAYLOAD (Base64URL encoded JSON)

<pre>
->It contains claims
->It is Base64URL-encoded JSON
->It is NOT encrypted
->It is cryptographically protected by the signature
->Payload is readable by anyone but trustable only after signature verification.

<hr>

What information payload includes

Claim	Meaning	    Purpose
sub	    Subject     (user id)	Identifies the user
iat	    Issued At	When this token was created
exp	    Expiry	    Hard expiry time
nbf 	Not Before	Token valid after this time
iss	    Issuer	    Who issued the token
aud	    Audience	Which service can accept it
jti	    JWT ID	    Unique token identifier

=>A JWT payload can legally include many other claims, but only some are recommended and some are dangerous.(not only these but there could be written many fields)

{
  "sub": "user-123",
  "iat": 1737465600,
  "exp": 1737466500,
  "iss": "auth-service",
  "aud": "orders-service",
  "jti": "uuid"
}

<hr>

<b>Decoding ≠ verification</b>
Decoding only shows data.
Verification proves the data is authentic and untampered.

<hr>

<b>How payload is protected(while signing or creating token)</b>
signature = Sign(
  SHA256(base64url(header) + "." + base64url(payload)),
  private_key
)

<hr>

<b>When payload is SAME</b>
Payload is byte-for-byte identical only if:
=>Same user (sub)
=>Same iat
=>Same exp
=>Same claims
=>Same order & values
This usually happens only if the same token is reissued intentionally.

<hr>

<b>When payload is DIFFERENT (most cases)</b>

=>Payload changes when any claim changes.
=>Common reasons:
=>Different user
=>New login
=>Token refresh
=>Token reissue
=>Role change
=>Different audience
➡ Payload differs
➡ Signature differs

<hr>


<b>How other services use payload</b>
1. Verify signature (public key)
2. Validate payload claims:
   - exp
   - iss
   - aud
3. Use payload for authorization


<hr>

<b>summary</b>
JWT payload contains user and token claims, is Base64-encoded and readable, protected by signature, changes on refresh due to time-based claims, and is trusted only after verification.

</pre>
<hr>

#### JWT Signature – Complete Notes (RS256)

<pre>

<b>What is a JWT Signature?</b>
A JWT signature is a cryptographic proof that:
=>The token was issued by a trusted authority (auth service)
=>The token content (header + payload) has not been modified
=>cant be decoded.
The signature does not contain user data, does not encrypt anything, and cannot be decoded into readable information.

<hr>

What it does NOT include
->User ID
->Email
->Password
->Roles
->iat, exp, jti
Any readable information

<hr>

What it actually includes

The signature is created from:
base64url(header) + "." + base64url(payload)

<br>

signature = RSA_sign(
  SHA256(header.payload),
  private_key
)

<hr>

What Happens If Header or Payload Changes?

Any change in even one bit of:
===>>header OR
===>>payload

causes ==>> new hash → new signature


Change	              Signature
Header   changes	❌ Different
Payload changes	    ❌ Different
Private key changes	❌ Different
Nothing changes	    ✅ Same

<hr>

When Can Two Signatures Be the Same?
Only if ALL are identical:
===>>Same Header
===>>Same Payload
===>>Same Private Key

This is rare and not recommended in production.

<hr>

Signature Behavior During Refresh Token Flow

Access token refresh:
Refresh token is used
New access token is issued

New token has:
=new iat
=new exp
=often new jti

➡ Payload changes
➡ Signature changes

Every refreshed access token has a new signature.

<hr>

Is Signature Used in Both Access & Refresh Tokens?

Access Token
✅ Signed
✅ Verified using public key
✅ Stateless
=>Short-lived
=>Signature is critical

Refresh toke:
-> not need,how ever used only in auth service

<hr>

How Can One Public Key Verify All Different Tokens?

Verify(
  signature,
  SHA256(header.payload),
  public_key
)

<hr>

Why Public Key Does NOT Care About User Data

The public key only answers:
“Was this token signed by the trusted private key?”

It does not answer:
=>Who the user is
=>What role they have
=>What permissions they get

Those are read from the payload after verification.

<hr>

Does the Auth Service Verify JWT Signatures?
✅ YES — Auth service also verifies JWT signatures
Verification is not only for other services.
<br>
Auth service SHOULD verify using the public key, even though it owns the private key.it can also verify with private key(but avoid)
Service	Signs	Verifies	Key Used
Auth Service	✅	✅	Public key
Other Services	❌	✅	Public key
Private Key	    🔐	 ❌	Signing only

<hr>

summary
JWT signature is a cryptographic checksum of header + payload, signed by a private key, unreadable by humans, used to prove integrity and issuer authenticity.
Every token instance has its own signature.
One public key can verify all tokens signed by the same private key.
</pre>

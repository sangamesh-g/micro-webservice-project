 openssl genrsa -out private.pem 2048<br>
 openssl rsa -in private.pem -pubout -out public.pem<br>

run these commands in command prompt(not in powershell)<br>

### H3***jwt***<br>
JWT is not “assigned” or “stored” per user.<br>
A JWT is generated on demand, and it encodes the user’s identity inside itself.<br>

***
3️⃣ Step-by-step: how a token is created for a user***<br>
## H2 Step 1: User logs in<br>
POST /auth/login/<br>
{
  "email": "user@example.com",<br>
  "password": "secret"<br>
}
<br><br>
## H2 Step 2: Django authenticates the user<br>
***user = User.objects.get(email=email)<br>
user.check_password(password)<br>
***<br><br>
At this moment:<br>
Django has a User object<br>
Example:<br>
user.id = UUID("c2b1a3f4-...")<br>
<br>
## H2 Step 3: JWT payload is constructed<br>
SimpleJWT creates a payload like:<br>
***{<br>
  "token_type": "access",<br>
  "exp": 1700000000,<br>
  "iat": 1699990000,<br>
  "jti": "random-uuid",<br>
  "user_id": "c2b1a3f4-9c1d-4b78-b9d1-abc123"<br>
}<br>
***
## H2 Step 4: Payload is signed (RS256)<br>
***signature = sign(<br>
  base64(header) + "." + base64(payload),<br>
  PRIVATE_KEY<br>
)
***<br>
## H2 Step 5: Token is returned to client<br><br>
The server forgets about it immediately.<br>
"No DB write.<br>
No session created."
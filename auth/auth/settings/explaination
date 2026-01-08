We deleted settings.py and created base.py to separate configuration by environment.

base.py → common settings (shared by all environments)
local.py → development settings
production.py → production settings

This makes the project clean, secure, and production-ready, especially for Docker and microservices.
That’s it.


->SECRET_KEY in local.py = any dummy/random string used only for development.
It does NOT need to be secure
It is NOT used in production
Example purpose: sessions, cookies, hashing in local dev
In production:
❌ Never hardcode
✅ Load from environment variableSECRET_KEY in local.py = any dummy/random string used only for development.
It does NOT need to be secure
It is NOT used in production
Example purpose: sessions, cookies, hashing in local dev

In production:
❌ Never hardcode
✅ Load from environment variable
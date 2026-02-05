from .base import *

DEBUG = False

ALLOWED_HOSTS = ["eat5star.com", "127.0.0.1", "localhost"]

# ==============================================================================
# PRODUCTION SECURITY SETTINGS
# ==============================================================================

# Enable secure cookies (HTTPS required)
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

# Additional production security
SECURE_SSL_REDIRECT = True  # Redirect HTTP to HTTPS
SECURE_HSTS_SECONDS = 31536000  # 1 year - tells browsers to always use HTTPS
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# ==============================================================================
# END PRODUCTION SECURITY
# ==============================================================================

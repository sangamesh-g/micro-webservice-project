from .base import *

DEBUG = False

ALLOWED_HOSTS = ["eat5star.com", "127.0.0.1", "localhost"]

# ==============================================================================
# PRODUCTION SECURITY SETTINGS
# ==============================================================================

# Enable secure cookies (HTTPS required)
# SESSION_COOKIE_SECURE = True  # Not needed - sessions disabled for JWT-only auth
CSRF_COOKIE_SECURE = True  # Still needed for Django admin CSRF protection

# HTTPS Security
SECURE_SSL_REDIRECT = True  # Redirect HTTP to HTTPS
SECURE_HSTS_SECONDS = 31536000  # 1 year - tells browsers to always use HTTPS
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Additional security headers
SECURE_CONTENT_TYPE_NOSNIFF = True  # Prevent MIME sniffing
SECURE_BROWSER_XSS_FILTER = True  # Enable browser XSS protection
X_FRAME_OPTIONS = 'DENY'  # Prevent clickjacking

# ==============================================================================
# END PRODUCTION SECURITY
# ==============================================================================

from rest_framework.throttling import SimpleRateThrottle
from common.utils.logging import get_client_ip

class ProfileRateThrottle(SimpleRateThrottle):
    scope = 'profile'

    def get_cache_key(self, request, view):
        # Limit based on the user making the request
        if request.user.is_authenticated:
            return f"throttle_{self.scope}_{request.user.id}"
        return None


class LoginRateThrottle(SimpleRateThrottle):
    """
    Rate limit login attempts to mitigate brute-force attacks.
    Keyed by IP and identifier (if present).
    """
    scope = 'login'

    def get_cache_key(self, request, view):
        ip = get_client_ip(request)
        if not ip:
            return None

        identifier = None
        if hasattr(request, "data"):
            identifier = (
                request.data.get("identifier")
                or request.data.get("email")
                or request.data.get("username")
            )

        if identifier:
            return f"throttle_{self.scope}_{ip}_{str(identifier).lower()}"

        return f"throttle_{self.scope}_{ip}"


class AuthRateThrottle(SimpleRateThrottle):
    """
    General throttle for auth endpoints (register/refresh/logout).
    """
    scope = 'auth'

    def get_cache_key(self, request, view):
        if request.user.is_authenticated:
            return f"throttle_{self.scope}_{request.user.id}"
        ip = get_client_ip(request)
        if not ip:
            return None
        return f"throttle_{self.scope}_{ip}"


class CommonRateThrottle(SimpleRateThrottle):
    """
    Global throttle for all non-auth endpoints that don't define their own.
    """
    scope = 'common'

    def get_cache_key(self, request, view):
        if request.user.is_authenticated:
            return f"throttle_{self.scope}_{request.user.id}"
        ip = get_client_ip(request)
        if not ip:
            return None
        return f"throttle_{self.scope}_{ip}"

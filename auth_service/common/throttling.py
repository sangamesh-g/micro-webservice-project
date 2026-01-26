from rest_framework.throttling import SimpleRateThrottle

class ProfileRateThrottle(SimpleRateThrottle):
    scope = 'profile'

    def get_cache_key(self, request, view):
        # Limit based on the user making the request
        if request.user.is_authenticated:
            return f"throttle_{self.scope}_{request.user.id}"
        return None
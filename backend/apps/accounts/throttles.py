from rest_framework.throttling import SimpleRateThrottle


class LoginRateThrottle(SimpleRateThrottle):
    """
    Rate limiter for the `/api/v1/auth/login/` endpoint to protect against
    brute-force password guessing attacks.

    Uses the `'login'` scope configured in `REST_FRAMEWORK['DEFAULT_THROTTLE_RATES']`.
    """

    scope = "login"

    def get_cache_key(self, request, view):
        ident = self.get_ident(request)
        return self.cache_format % {
            "scope": self.scope,
            "ident": ident,
        }

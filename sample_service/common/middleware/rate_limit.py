import logging
import time
from typing import Dict, List, Optional, Tuple

from django.conf import settings
from django.core.cache import cache
from django.http import JsonResponse

logger = logging.getLogger("common.middleware")


def _parse_rate(rate_value: str) -> Tuple[int, int]:
    """
    Convert rate string like '60/min' to (limit, window_seconds).
    """
    limit_text, period = rate_value.split("/", 1)
    limit = int(limit_text.strip())
    period = period.strip().lower()

    if period in {"s", "sec", "second", "seconds"}:
        return limit, 1
    if period in {"m", "min", "minute", "minutes"}:
        return limit, 60
    if period in {"h", "hour", "hours"}:
        return limit, 3600
    if period in {"d", "day", "days"}:
        return limit, 86400
    raise ValueError(f"Unsupported rate period: {period}")


class RateLimitMiddleware:
    """
    Global middleware-level rate limiting.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.enabled = bool(getattr(settings, "RATE_LIMIT_ENABLED", True))
        configured_rules = getattr(settings, "RATE_LIMIT_RULES", {})
        # Longest prefix first so specific rules win.
        self.rules: List[Tuple[str, str, int, int]] = []
        for prefix, rate in configured_rules.items():
            limit, window = _parse_rate(rate)
            self.rules.append((prefix, rate, limit, window))
        self.rules.sort(key=lambda item: len(item[0]), reverse=True)

    def __call__(self, request):
        if not self.enabled:
            return self.get_response(request)

        rule = self._match_rule(request.path)
        if rule:
            prefix, rate_text, limit, window = rule
            key, identifier = self._build_cache_key(request, prefix, window)
            allowed, count, retry_after = self._allow_request(key, limit, window)
            if not allowed:
                logger.warning(
                    "Rate limit exceeded | path=%s | identifier=%s | limit=%s | window=%ss",
                    request.path,
                    identifier,
                    limit,
                    window,
                )
                response = JsonResponse(
                    {
                        "success": False,
                        "message": "Rate limit exceeded",
                        "error_code": "rate_limit_exceeded",
                        "detail": f"Allowed {rate_text} for this endpoint",
                        "retry_after_seconds": retry_after,
                    },
                    status=429,
                )
                response["Retry-After"] = str(retry_after)
                response["X-RateLimit-Limit"] = str(limit)
                response["X-RateLimit-Remaining"] = "0"
                response["X-RateLimit-Reset"] = str(int(time.time()) + retry_after)
                return response

            request.rate_limit_meta = {
                "limit": limit,
                "remaining": max(limit - count, 0),
                "rate": rate_text,
            }

        response = self.get_response(request)

        meta: Optional[Dict] = getattr(request, "rate_limit_meta", None)
        if meta:
            response["X-RateLimit-Limit"] = str(meta["limit"])
            response["X-RateLimit-Remaining"] = str(meta["remaining"])
        return response

    def _match_rule(self, path: str) -> Optional[Tuple[str, str, int, int]]:
        for prefix, rate_text, limit, window in self.rules:
            if path.startswith(prefix):
                return (prefix, rate_text, limit, window)
        return None

    def _build_cache_key(self, request, prefix: str, window: int) -> Tuple[str, str]:
        identifier = self._request_identifier(request)
        bucket = int(time.time()) // window
        return f"rate_limit:{prefix}:{identifier}:{bucket}", identifier

    def _request_identifier(self, request) -> str:
        if getattr(request, "is_service_request", False) and getattr(request, "service_name", None):
            return f"service:{request.service_name}"

        user = getattr(request, "user", None)
        if user and getattr(user, "is_authenticated", False):
            return f"user:{user.id}"

        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            ip = x_forwarded_for.split(",")[0].strip()
        else:
            ip = request.META.get("REMOTE_ADDR", "unknown")
        return f"ip:{ip}"

    def _allow_request(self, key: str, limit: int, window: int) -> Tuple[bool, int, int]:
        if cache.add(key, 1, timeout=window + 1):
            return True, 1, window

        try:
            count = cache.incr(key)
        except ValueError:
            cache.set(key, 1, timeout=window + 1)
            count = 1

        now = int(time.time())
        retry_after = window - (now % window)
        return count <= limit, count, retry_after

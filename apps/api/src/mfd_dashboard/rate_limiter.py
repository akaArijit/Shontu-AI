"""Rate limiting for API endpoints with Redis backend and in-memory fallback."""

from __future__ import annotations

import os
import time
import threading
from dataclasses import dataclass
from typing import Optional

try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    redis = None
    REDIS_AVAILABLE = False

from fastapi import HTTPException, Request

from mfd_dashboard.core.settings import API_PREFIX


@dataclass
class RateLimitConfig:
    """Configuration for a rate limit policy."""
    requests_per_minute: int
    requests_per_hour: int
    admin_requests_per_minute: int
    admin_requests_per_hour: int


def get_default_rate_limits() -> RateLimitConfig:
    """Get default rate limit configuration from environment variables.
    
    This function reads environment variables dynamically each time it's called,
    ensuring that configuration changes take effect immediately without requiring
    a module reload.
    """
    return RateLimitConfig(
        requests_per_minute=int(os.getenv("RATE_LIMIT_RPM", "30")),
        requests_per_hour=int(os.getenv("RATE_LIMIT_RPH", "500")),
        admin_requests_per_minute=int(os.getenv("RATE_LIMIT_ADMIN_RPM", "120")),
        admin_requests_per_hour=int(os.getenv("RATE_LIMIT_ADMIN_RPH", "2000")),
    )


class _DynamicRateLimitConfig:
    """Dynamic rate limit configuration that reads environment variables on attribute access.
    
    This provides backwards compatibility for code that accesses DEFAULT_RATE_LIMITS
    as an object with attributes, while ensuring environment variables are read
    dynamically on each attribute access.
    """
    def __getattr__(self, name: str) -> int:
        if name == "requests_per_minute":
            return int(os.getenv("RATE_LIMIT_RPM", "30"))
        elif name == "requests_per_hour":
            return int(os.getenv("RATE_LIMIT_RPH", "500"))
        elif name == "admin_requests_per_minute":
            return int(os.getenv("RATE_LIMIT_ADMIN_RPM", "120"))
        elif name == "admin_requests_per_hour":
            return int(os.getenv("RATE_LIMIT_ADMIN_RPH", "2000"))
        raise AttributeError(f"'DynamicRateLimitConfig' object has no attribute '{name}'")


# Backwards compatible dynamic rate limit configuration
# Reads environment variables dynamically on each attribute access
DEFAULT_RATE_LIMITS = _DynamicRateLimitConfig()

# Per-endpoint overrides (endpoint -> (rpm, rph) for viewers, (rpm, rph) for admins)
ENDPOINT_RATE_LIMITS: dict[str, tuple[tuple[int, int], tuple[int, int]]] = {
    "/imports/preview": ((10, 100), (30, 300)),
    "/imports/{import_id}/confirm": ((10, 50), (30, 150)),
    "/benchmarks/levels/refresh": ((5, 20), (15, 60)),
    "/benchmarks/levels/refresh/{job_id}/retry": ((10, 30), (30, 90)),
    "/benchmarks/levels/refresh/{job_id}/cancel": ((10, 30), (30, 90)),
    "/benchmarks/levels/refresh/recover-stale": ((2, 5), (10, 30)),
}

# Redis client (optional)
_redis_client: Optional[Any] = None
_redis_available: bool = False


def get_redis_client() -> Optional[Any]:
    """Get or create Redis client if available."""
    global _redis_client, _redis_available
    
    if _redis_client is not None:
        return _redis_client
    
    if not REDIS_AVAILABLE:
        return None
    
    redis_url = os.getenv("REDIS_URL")
    if not redis_url:
        return None
    
    try:
        _redis_client = redis.from_url(redis_url, decode_responses=True)
        # Test connection
        _redis_client.ping()
        _redis_available = True
        return _redis_client
    except Exception:
        _redis_available = False
        _redis_client = None
        return None


class InMemoryRateLimiter:
    """Thread-safe in-memory rate limiter for single-worker deployments."""
    
    def __init__(self):
        self._lock = threading.Lock()
        self._minute_buckets: dict[str, list[float]] = {}
        self._hour_buckets: dict[str, list[float]] = {}
    
    def _clean_old_entries(self, buckets: dict[str, list[float]], window_seconds: float):
        """Remove entries older than the window."""
        now = time.time()
        cutoff = now - window_seconds
        for key in list(buckets.keys()):
            buckets[key] = [ts for ts in buckets[key] if ts > cutoff]
            if not buckets[key]:
                del buckets[key]
    
    def check_and_increment(
        self,
        key: str,
        minute_limit: int,
        hour_limit: int,
    ) -> tuple[bool, dict[str, int]]:
        """
        Check if request is within limits and increment counters.
        
        Returns (allowed, headers_dict) where headers_dict contains:
        - X-RateLimit-Limit-Minute
        - X-RateLimit-Remaining-Minute
        - X-RateLimit-Limit-Hour
        - X-RateLimit-Remaining-Hour
        - Retry-After (if not allowed)
        """
        now = time.time()
        
        with self._lock:
            # Clean old entries
            self._clean_old_entries(self._minute_buckets, 60)
            self._clean_old_entries(self._hour_buckets, 3600)
            
            # Get current counts
            minute_key = f"{key}:minute"
            hour_key = f"{key}:hour"
            
            minute_count = len(self._minute_buckets.get(minute_key, []))
            hour_count = len(self._hour_buckets.get(hour_key, []))
            
            # Check limits
            if minute_count >= minute_limit or hour_count >= hour_limit:
                # Calculate retry-after (seconds until oldest entry expires)
                oldest_minute = min(self._minute_buckets.get(minute_key, [now])) if self._minute_buckets.get(minute_key) else now
                oldest_hour = min(self._hour_buckets.get(hour_key, [now])) if self._hour_buckets.get(hour_key) else now
                
                retry_after = int(max(
                    oldest_minute + 60 - now,
                    oldest_hour + 3600 - now,
                    1
                ))
                
                return False, {
                    "X-RateLimit-Limit-Minute": str(minute_limit),
                    "X-RateLimit-Remaining-Minute": "0",
                    "X-RateLimit-Limit-Hour": str(hour_limit),
                    "X-RateLimit-Remaining-Hour": "0",
                    "Retry-After": str(retry_after),
                }
            
            # Increment counters
            self._minute_buckets.setdefault(minute_key, []).append(now)
            self._hour_buckets.setdefault(hour_key, []).append(now)
            
            return True, {
                "X-RateLimit-Limit-Minute": str(minute_limit),
                "X-RateLimit-Remaining-Minute": str(minute_limit - minute_count - 1),
                "X-RateLimit-Limit-Hour": str(hour_limit),
                "X-RateLimit-Remaining-Hour": str(hour_limit - hour_count - 1),
            }


class RedisRateLimiter:
    """Redis-backed rate limiter for multi-worker deployments."""
    
    def __init__(self, client: Any):
        self.client = client
    
    def check_and_increment(
        self,
        key: str,
        minute_limit: int,
        hour_limit: int,
    ) -> tuple[bool, dict[str, int]]:
        """
        Check if request is within limits using Redis sorted sets.
        Uses sliding window log algorithm.
        """
        now = time.time()
        minute_key = f"ratelimit:{key}:minute"
        hour_key = f"ratelimit:{key}:hour"
        
        pipe = self.client.pipeline()
        
        # Remove old entries
        pipe.zremrangebyscore(minute_key, 0, now - 60)
        pipe.zremrangebyscore(hour_key, 0, now - 3600)
        
        # Count current entries
        pipe.zcard(minute_key)
        pipe.zcard(hour_key)
        
        results = pipe.execute()
        minute_count = results[2]
        hour_count = results[3]
        
        if minute_count >= minute_limit or hour_count >= hour_limit:
            # Get oldest entries for retry-after
            oldest_minute = self.client.zrange(minute_key, 0, 0, withscores=True)
            oldest_hour = self.client.zrange(hour_key, 0, 0, withscores=True)
            
            retry_after = 1
            if oldest_minute:
                retry_after = max(retry_after, int(oldest_minute[0][1] + 60 - now))
            if oldest_hour:
                retry_after = max(retry_after, int(oldest_hour[0][1] + 3600 - now))
            retry_after = max(retry_after, 1)
            
            return False, {
                "X-RateLimit-Limit-Minute": str(minute_limit),
                "X-RateLimit-Remaining-Minute": "0",
                "X-RateLimit-Limit-Hour": str(hour_limit),
                "X-RateLimit-Remaining-Hour": "0",
                "Retry-After": str(retry_after),
            }
        
        # Add current request
        request_id = f"{now}:{os.urandom(8).hex()}"
        pipe.zadd(minute_key, {request_id: now})
        pipe.zadd(hour_key, {request_id: now})
        pipe.expire(minute_key, 120)  # 2 minutes TTL
        pipe.expire(hour_key, 7200)   # 2 hours TTL
        pipe.execute()
        
        return True, {
            "X-RateLimit-Limit-Minute": str(minute_limit),
            "X-RateLimit-Remaining-Minute": str(minute_limit - minute_count - 1),
            "X-RateLimit-Limit-Hour": str(hour_limit),
            "X-RateLimit-Remaining-Hour": str(hour_limit - hour_count - 1),
        }


# Global limiter instance
_in_memory_limiter = InMemoryRateLimiter()
_redis_limiter: Optional[RedisRateLimiter] = None


def get_rate_limiter() -> InMemoryRateLimiter | RedisRateLimiter:
    """Get the appropriate rate limiter based on Redis availability."""
    global _redis_limiter
    
    if _redis_available:
        redis_client = get_redis_client()
        if redis_client:
            if _redis_limiter is None:
                _redis_limiter = RedisRateLimiter(redis_client)
            return _redis_limiter
    
    return _in_memory_limiter


def get_client_identifier(request: Request) -> str:
    """Extract client identifier from request (API key or IP)."""
    # Try API key first
    api_key = request.headers.get("X-API-Key")
    if api_key:
        return f"apikey:{api_key[:16]}"  # Use prefix for privacy
    
    # Fall back to IP
    client_ip = request.client.host if request.client else "unknown"
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        client_ip = forwarded.split(",")[0].strip()
    return f"ip:{client_ip}"


def get_role_limits(request: Request, endpoint: str) -> tuple[int, int]:
    """Get rate limits based on user role and endpoint."""
    # Check for endpoint-specific limits
    endpoint_key = endpoint
    for pattern in ENDPOINT_RATE_LIMITS:
        if endpoint == pattern or (pattern.endswith("{job_id}") and endpoint.startswith(pattern.replace("{job_id}", ""))):
            viewer_limits, admin_limits = ENDPOINT_RATE_LIMITS[pattern]
            break
    else:
        viewer_limits = (DEFAULT_RATE_LIMITS.requests_per_minute, DEFAULT_RATE_LIMITS.requests_per_hour)
        admin_limits = (DEFAULT_RATE_LIMITS.admin_requests_per_minute, DEFAULT_RATE_LIMITS.admin_requests_per_hour)
    
    # Check if user is admin (based on role in request state)
    is_admin = False
    if hasattr(request.state, "user"):
        is_admin = getattr(request.state.user, "role", "") == "admin"
    
    return admin_limits if is_admin else viewer_limits


def apply_rate_limit(request: Request, endpoint: str) -> dict[str, str]:
    """
    Apply rate limiting to a request.
    
    Returns headers to add to the response.
    Raises HTTPException(429) if rate limited.
    """
    client_id = get_client_identifier(request)
    rate_key = f"{endpoint}:{client_id}"
    
    rpm, rph = get_role_limits(request, endpoint)
    limiter = get_rate_limiter()
    
    allowed, headers = limiter.check_and_increment(rate_key, rpm, rph)
    
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Please slow down your requests.",
            headers=headers,
        )
    
    return headers


def normalize_endpoint(path: str) -> str:
    """Normalize endpoint path for rate limiting (replace path params with placeholders)."""
    # Replace UUIDs and numeric IDs with placeholders
    import re
    # UUID pattern
    path = re.sub(r'/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', '/{uuid}', path)
    # Numeric IDs
    path = re.sub(r'/\d+(?=/|$)', '/{id}', path)
    return path
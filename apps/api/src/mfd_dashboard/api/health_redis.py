"""Redis health check utilities."""

from __future__ import annotations

import time
from typing import Any, Optional

from mfd_dashboard.rate_limiter import get_redis_client


async def check_redis_health(timeout: float = 3.0) -> bool:
    """
    Check Redis connectivity with timeout.
    
    Args:
        timeout: Maximum time to wait for Redis response in seconds.
        
    Returns:
        True if Redis is healthy, False otherwise.
    """
    client = get_redis_client()
    if not client:
        return False
    
    try:
        # Use a simple ping with timeout
        start = time.perf_counter()
        result = await asyncio_wait_for(client.ping(), timeout)
        return result is True
    except Exception:
        return False


async def asyncio_wait_for(awaitable, timeout: float):
    """Wait for an awaitable with timeout."""
    import asyncio
    try:
        return await asyncio.wait_for(awaitable, timeout=timeout)
    except Exception:
        return False
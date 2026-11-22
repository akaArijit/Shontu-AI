"""In-memory cache for expensive computations."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from threading import Lock
from typing import Any, Optional

# Global cache instances
_benchmark_levels_cache: Optional["CacheEntry"] = None
_dashboard_cache: Optional["CacheEntry"] = None
_benchmark_graph_cache: Optional["CacheEntry"] = None
_benchmark_mappings_cache: Optional["CacheEntry"] = None
_benchmark_coverage_cache: Optional["CacheEntry"] = None
_benchmark_summaries_cache: Optional["CacheEntry"] = None
_benchmark_names_cache: Optional["CacheEntry"] = None
_benchmark_levels_lock = Lock()
_dashboard_lock = Lock()
_benchmark_graph_lock = Lock()
_benchmark_mappings_lock = Lock()
_benchmark_coverage_lock = Lock()
_benchmark_summaries_lock = Lock()
_benchmark_names_lock = Lock()

# Cache TTL: 5 minutes for benchmark levels, 1 minute for dashboard, 2 minutes for graph, 2 minutes for mappings, 5 minutes for coverage, 5 minutes for summaries, 5 minutes for benchmark names
BENCHMARK_LEVELS_TTL = timedelta(minutes=5)
DASHBOARD_TTL = timedelta(minutes=1)
BENCHMARK_GRAPH_TTL = timedelta(minutes=2)
BENCHMARK_MAPPINGS_TTL = timedelta(minutes=2)
BENCHMARK_COVERAGE_TTL = timedelta(minutes=5)
BENCHMARK_SUMMARIES_TTL = timedelta(minutes=5)
BENCHMARK_NAMES_TTL = timedelta(minutes=5)


@dataclass
class CacheEntry:
    data: Any
    timestamp: datetime
    ttl: timedelta

    def is_valid(self) -> bool:
        return datetime.now() - self.timestamp < self.ttl


def get_benchmark_levels_cache() -> Optional[Any]:
    """Get cached benchmark levels if valid."""
    global _benchmark_levels_cache
    with _benchmark_levels_lock:
        if _benchmark_levels_cache is not None and _benchmark_levels_cache.is_valid():
            return _benchmark_levels_cache.data
        return None


def set_benchmark_levels_cache(data: Any) -> None:
    """Set benchmark levels cache."""
    global _benchmark_levels_cache
    with _benchmark_levels_lock:
        _benchmark_levels_cache = CacheEntry(
            data=data,
            timestamp=datetime.now(),
            ttl=BENCHMARK_LEVELS_TTL,
        )


def invalidate_benchmark_levels_cache() -> None:
    """Invalidate benchmark levels cache."""
    global _benchmark_levels_cache
    with _benchmark_levels_lock:
        _benchmark_levels_cache = None


def get_dashboard_cache() -> Optional[Any]:
    """Get cached dashboard if valid."""
    global _dashboard_cache
    with _dashboard_lock:
        if _dashboard_cache is not None and _dashboard_cache.is_valid():
            return _dashboard_cache.data
        return None


def set_dashboard_cache(data: Any) -> None:
    """Set dashboard cache."""
    global _dashboard_cache
    with _dashboard_lock:
        _dashboard_cache = CacheEntry(
            data=data,
            timestamp=datetime.now(),
            ttl=DASHBOARD_TTL,
        )


def invalidate_dashboard_cache() -> None:
    """Invalidate dashboard cache."""
    global _dashboard_cache
    with _dashboard_lock:
        _dashboard_cache = None


def invalidate_all_caches() -> None:
    """Invalidate all caches (call after data import)."""
    invalidate_benchmark_levels_cache()
    invalidate_dashboard_cache()
    invalidate_benchmark_graph_cache()
    invalidate_benchmark_mappings_cache()
    invalidate_benchmark_coverage_cache()


def get_benchmark_mappings_cache() -> Optional[Any]:
    """Get cached benchmark mappings if valid."""
    global _benchmark_mappings_cache
    with _benchmark_mappings_lock:
        if _benchmark_mappings_cache is not None and _benchmark_mappings_cache.is_valid():
            return _benchmark_mappings_cache.data
        return None


def set_benchmark_mappings_cache(data: Any) -> None:
    """Set benchmark mappings cache."""
    global _benchmark_mappings_cache
    with _benchmark_mappings_lock:
        _benchmark_mappings_cache = CacheEntry(
            data=data,
            timestamp=datetime.now(),
            ttl=BENCHMARK_MAPPINGS_TTL,
        )


def invalidate_benchmark_mappings_cache() -> None:
    """Invalidate benchmark mappings cache."""
    global _benchmark_mappings_cache
    with _benchmark_mappings_lock:
        _benchmark_mappings_cache = None


def get_benchmark_graph_cache() -> Optional[Any]:
    """Get cached benchmark graph if valid."""
    global _benchmark_graph_cache
    with _benchmark_graph_lock:
        if _benchmark_graph_cache is not None and _benchmark_graph_cache.is_valid():
            return _benchmark_graph_cache.data
        return None


def set_benchmark_graph_cache(data: Any) -> None:
    """Set benchmark graph cache."""
    global _benchmark_graph_cache
    with _benchmark_graph_lock:
        _benchmark_graph_cache = CacheEntry(
            data=data,
            timestamp=datetime.now(),
            ttl=BENCHMARK_GRAPH_TTL,
        )


def invalidate_benchmark_graph_cache() -> None:
    """Invalidate benchmark graph cache."""
    global _benchmark_graph_cache
    with _benchmark_graph_lock:
        _benchmark_graph_cache = None


def get_benchmark_coverage_cache() -> Optional[Any]:
    """Get cached benchmark coverage if valid."""
    global _benchmark_coverage_cache
    with _benchmark_coverage_lock:
        if _benchmark_coverage_cache is not None and _benchmark_coverage_cache.is_valid():
            return _benchmark_coverage_cache.data
        return None


def set_benchmark_coverage_cache(data: Any) -> None:
    """Set benchmark coverage cache."""
    global _benchmark_coverage_cache
    with _benchmark_coverage_lock:
        _benchmark_coverage_cache = CacheEntry(
            data=data,
            timestamp=datetime.now(),
            ttl=BENCHMARK_COVERAGE_TTL,
        )


def invalidate_benchmark_coverage_cache() -> None:
    """Invalidate benchmark coverage cache."""
    global _benchmark_coverage_cache
    with _benchmark_coverage_lock:
        _benchmark_coverage_cache = None


def get_benchmark_summaries_cache() -> Optional[Any]:
    """Get cached benchmark summaries if valid."""
    global _benchmark_summaries_cache
    with _benchmark_summaries_lock:
        if _benchmark_summaries_cache is not None and _benchmark_summaries_cache.is_valid():
            return _benchmark_summaries_cache.data
        return None


def set_benchmark_summaries_cache(data: Any) -> None:
    """Set benchmark summaries cache."""
    global _benchmark_summaries_cache
    with _benchmark_summaries_lock:
        _benchmark_summaries_cache = CacheEntry(
            data=data,
            timestamp=datetime.now(),
            ttl=BENCHMARK_SUMMARIES_TTL,
        )


def invalidate_benchmark_summaries_cache() -> None:
    """Invalidate benchmark summaries cache."""
    global _benchmark_summaries_cache
    with _benchmark_summaries_lock:
        _benchmark_summaries_cache = None


def get_benchmark_names_cache() -> Optional[Any]:
    """Get cached benchmark names if valid."""
    global _benchmark_names_cache
    with _benchmark_names_lock:
        if _benchmark_names_cache is not None and _benchmark_names_cache.is_valid():
            return _benchmark_names_cache.data
        return None


def set_benchmark_names_cache(data: Any) -> None:
    """Set benchmark names cache."""
    global _benchmark_names_cache
    with _benchmark_names_lock:
        _benchmark_names_cache = CacheEntry(
            data=data,
            timestamp=datetime.now(),
            ttl=BENCHMARK_NAMES_TTL,
        )


def invalidate_benchmark_names_cache() -> None:
    """Invalidate benchmark names cache."""
    global _benchmark_names_cache
    with _benchmark_names_lock:
        _benchmark_names_cache = None


def invalidate_all_caches() -> None:
    """Invalidate all caches (call after data import)."""
    invalidate_benchmark_levels_cache()
    invalidate_dashboard_cache()
    invalidate_benchmark_graph_cache()
    invalidate_benchmark_mappings_cache()
    invalidate_benchmark_coverage_cache()
    invalidate_benchmark_summaries_cache()
    invalidate_benchmark_names_cache()
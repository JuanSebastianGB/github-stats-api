"""In-memory cache with ETag and TTL support.

This cache provides:
- TTL (Time-To-Live) expiration
- ETag validation support (304 Not Modified)
- Thread-safe operations using asyncio locks
"""

import asyncio
import hashlib
import time
from dataclasses import dataclass, field
from typing import Any, Generic, TypeVar

T = TypeVar("T")


@dataclass
class CacheEntry(Generic[T]):
    """Represents a cached value with metadata.

    Attributes:
        value: The cached data
        etag: ETag for conditional requests
        created_at: Unix timestamp when the entry was created
        expires_at: Unix timestamp when the entry expires
        ttl: Time-to-live in seconds
    """

    value: T
    etag: str | None = None
    created_at: float = field(default_factory=time.time)
    expires_at: float | None = None
    ttl: int | None = None

    def __post_init__(self) -> None:
        """Set expiration time if TTL is provided."""
        if self.ttl is not None and self.ttl >= 0:
            self.expires_at = self.created_at + self.ttl

    @property
    def is_expired(self) -> bool:
        """Check if the cache entry has expired."""
        if self.expires_at is None:
            return False
        return time.time() > self.expires_at

    @property
    def age(self) -> float:
        """Get the age of the cache entry in seconds."""
        return time.time() - self.created_at

    def is_stale(self, max_age: int | None = None) -> bool:
        """Check if the cache entry is stale based on max_age.

        Args:
            max_age: Maximum age in seconds before considering stale

        Returns:
            True if entry is expired or older than max_age
        """
        if self.is_expired:
            return True
        if max_age is not None and self.age > max_age:
            return True
        return False

    def to_etag_value(self) -> str:
        """Generate an ETag value for this entry.

        Returns:
            MD5 hash of the value as the ETag
        """
        if self.etag:
            return self.etag
        # Generate ETag from value content
        content = str(self.value).encode("utf-8")
        return hashlib.md5(content).hexdigest()


@dataclass
class CacheStats:
    """Statistics for cache performance."""

    hits: int = 0
    misses: int = 0
    expirations: int = 0
    etag_validations: int = 0
    etag_not_modified: int = 0

    @property
    def hit_rate(self) -> float:
        """Calculate cache hit rate."""
        total = self.hits + self.misses
        if total == 0:
            return 0.0
        return self.hits / total


class MemoryCache:
    """Thread-safe in-memory cache with ETag and TTL support.

    Features:
    - TTL (Time-To-Live) expiration
    - ETag support for conditional requests
    - Async-safe with asyncio locks
    - Configurable default TTL
    - Statistics tracking

    Example:
        >>> cache = MemoryCache(default_ttl=300)
        >>> await cache.set("repo:owner/repo", data, etag="abc123")
        >>> entry = await cache.get("repo:owner/repo")
        >>> if entry:
        ...     print(entry.value)
    """

    def __init__(self, default_ttl: int = 300, max_size: int = 1000) -> None:
        """Initialize the cache.

        Args:
            default_ttl: Default time-to-live in seconds (default: 300 = 5 minutes)
            max_size: Maximum number of entries (default: 1000)
        """
        self.default_ttl = default_ttl
        self.max_size = max_size
        self._cache: dict[str, CacheEntry] = {}
        self._lock = asyncio.Lock()
        self._stats = CacheStats()

    async def set(
        self,
        key: str,
        value: Any,
        ttl: int | None = None,
        etag: str | None = None,
    ) -> CacheEntry:
        """Store a value in the cache.

        Args:
            key: Cache key
            value: Value to cache
            ttl: Time-to-live in seconds (uses default if None)
            etag: Optional ETag for conditional requests

        Returns:
            The created CacheEntry
        """
        async with self._lock:
            # Evict oldest if at capacity
            if len(self._cache) >= self.max_size:
                await self._evict_oldest()

            ttl = ttl or self.default_ttl
            entry = CacheEntry(value=value, ttl=ttl, etag=etag)
            self._cache[key] = entry
            return entry

    async def get(self, key: str) -> CacheEntry | None:
        """Retrieve a value from the cache.

        Args:
            key: Cache key

        Returns:
            CacheEntry if found and not expired, None otherwise
        """
        async with self._lock:
            entry = self._cache.get(key)
            if entry is None:
                self._stats.misses += 1
                return None

            if entry.is_expired:
                del self._cache[key]
                self._stats.expirations += 1
                self._stats.misses += 1
                return None

            self._stats.hits += 1
            return entry

    async def get_etag(self, key: str) -> str | None:
        """Get the ETag for a cached key.

        Args:
            key: Cache key

        Returns:
            ETag string if found, None otherwise
        """
        entry = await self.get(key)
        return entry.etag if entry else None

    async def check_etag(self, key: str, client_etag: str | None) -> bool:
        """Check if the cached ETag matches the client's ETag.

        This can be used to return 304 Not Modified response.

        Args:
            key: Cache key
            client_etag: ETag from the client

        Returns:
            True if ETags match and cache is valid
        """
        if not client_etag:
            return False

        async with self._lock:
            entry = self._cache.get(key)
            if entry is None:
                return False

            if entry.is_expired:
                del self._cache[key]
                self._stats.expirations += 1
                return False

            self._stats.etag_validations += 1
            is_match = entry.etag == client_etag

            if is_match:
                self._stats.etag_not_modified += 1

            return is_match

    async def invalidate(self, key: str) -> bool:
        """Remove a key from the cache.

        Args:
            key: Cache key

        Returns:
            True if key was found and removed
        """
        async with self._lock:
            if key in self._cache:
                del self._cache[key]
                return True
            return False

    async def clear(self) -> None:
        """Clear all entries from the cache."""
        async with self._lock:
            self._cache.clear()
            self._stats = CacheStats()

    async def cleanup_expired(self) -> int:
        """Remove all expired entries.

        Returns:
            Number of entries removed
        """
        async with self._lock:
            expired_keys = [
                key for key, entry in self._cache.items() if entry.is_expired
            ]
            for key in expired_keys:
                del self._cache[key]
            self._stats.expirations += len(expired_keys)
            return len(expired_keys)

    async def _evict_oldest(self) -> None:
        """Evict the oldest entry from the cache."""
        if not self._cache:
            return
        oldest_key = min(self._cache.keys(), key=lambda k: self._cache[k].created_at)
        del self._cache[oldest_key]

    @property
    def size(self) -> int:
        """Get the current number of cached entries."""
        return len(self._cache)

    @property
    def stats(self) -> CacheStats:
        """Get cache statistics (thread-safe copy)."""
        return CacheStats(
            hits=self._stats.hits,
            misses=self._stats.misses,
            expirations=self._stats.expirations,
            etag_validations=self._stats.etag_validations,
            etag_not_modified=self._stats.etag_not_modified,
        )

    def get_stats_summary(self) -> dict[str, Any]:
        """Get a summary of cache statistics.

        Returns:
            Dictionary with statistics
        """
        s = self.stats
        return {
            "size": self.size,
            "max_size": self.max_size,
            "hits": s.hits,
            "misses": s.misses,
            "hit_rate": f"{s.hit_rate:.2%}",
            "expirations": s.expirations,
            "etag_validations": s.etag_validations,
            "etag_not_modified": s.etag_not_modified,
        }

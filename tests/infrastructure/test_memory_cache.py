"""Tests for MemoryCache."""

import pytest
import asyncio
import time

from github_stats.infrastructure.cache.memory_cache import (
    CacheEntry,
    CacheStats,
    MemoryCache,
)


class TestCacheEntry:
    """Test CacheEntry value object."""

    def test_cache_entry_creation(self):
        """Test creating a CacheEntry."""
        entry = CacheEntry(value={"data": "test"}, ttl=60, etag="abc123")

        assert entry.value == {"data": "test"}
        assert entry.etag == "abc123"
        assert entry.ttl == 60

    def test_cache_entry_with_default_ttl(self):
        """Test CacheEntry with default TTL."""
        entry = CacheEntry(value="test")

        assert entry.ttl is None
        assert entry.expires_at is None

    def test_cache_entry_with_ttl(self):
        """Test CacheEntry calculates expires_at."""
        before = time.time()
        entry = CacheEntry(value="test", ttl=60)
        after = time.time()

        assert entry.expires_at is not None
        assert before + 60 <= entry.expires_at <= after + 60

    def test_is_expired_false(self):
        """Test is_expired returns False when not expired."""
        entry = CacheEntry(value="test", ttl=60)
        # Sleep a tiny bit to ensure time has advanced
        time.sleep(0.01)

        assert entry.is_expired is False

    def test_is_expired_true(self):
        """Test is_expired returns True when expired."""
        entry = CacheEntry(value="test", ttl=0)  # Immediate expiration
        # Wait a tiny bit
        time.sleep(0.01)

        assert entry.is_expired is True

    def test_age(self):
        """Test age property."""
        entry = CacheEntry(value="test", ttl=60)
        time.sleep(0.05)

        age = entry.age
        assert age > 0
        assert age < 1  # Should be less than 1 second

    def test_is_stale_with_max_age(self):
        """Test is_stale with max_age parameter."""
        entry = CacheEntry(value="test", ttl=60)

        # Should not be stale with high max_age
        assert entry.is_stale(max_age=3600) is False

        # Should be stale with max_age=0
        time.sleep(0.01)
        assert entry.is_stale(max_age=0) is True

    def test_to_etag_value(self):
        """Test generating ETag from value."""
        entry = CacheEntry(value="test data")

        etag = entry.to_etag_value()

        # Should be an MD5 hash
        assert len(etag) == 32
        assert all(c in "0123456789abcdef" for c in etag)

    def test_to_etag_value_custom(self):
        """Test using custom ETag."""
        entry = CacheEntry(value="test", etag="custom_etag")

        assert entry.to_etag_value() == "custom_etag"


class TestCacheStats:
    """Test CacheStats."""

    def test_cache_stats_default(self):
        """Test default CacheStats."""
        stats = CacheStats()

        assert stats.hits == 0
        assert stats.misses == 0
        assert stats.expirations == 0
        assert stats.etag_validations == 0
        assert stats.etag_not_modified == 0

    def test_hit_rate_calculation(self):
        """Test hit_rate calculation."""
        stats = CacheStats(hits=80, misses=20)

        assert stats.hit_rate == 0.8

    def test_hit_rate_zero_total(self):
        """Test hit_rate when no requests."""
        stats = CacheStats()

        assert stats.hit_rate == 0.0


class TestMemoryCache:
    """Test MemoryCache."""

    @pytest.mark.asyncio
    async def test_set_and_get(self):
        """Test basic set and get operations."""
        cache = MemoryCache()

        await cache.set("key1", {"data": "value1"})

        entry = await cache.get("key1")

        assert entry is not None
        assert entry.value == {"data": "value1"}

    @pytest.mark.asyncio
    async def test_get_nonexistent(self):
        """Test getting a nonexistent key."""
        cache = MemoryCache()

        entry = await cache.get("nonexistent")

        assert entry is None

    @pytest.mark.asyncio
    async def test_get_after_expiration(self):
        """Test getting a key after it expires."""
        cache = MemoryCache()

        await cache.set("key1", "value1", ttl=1)

        # Wait for expiration
        await asyncio.sleep(1.1)

        entry = await cache.get("key1")

        assert entry is None

    @pytest.mark.asyncio
    async def test_invalidate(self):
        """Test invalidating a key."""
        cache = MemoryCache()

        await cache.set("key1", "value1")

        result = await cache.invalidate("key1")

        assert result is True

        entry = await cache.get("key1")
        assert entry is None

    @pytest.mark.asyncio
    async def test_invalidate_nonexistent(self):
        """Test invalidating a nonexistent key."""
        cache = MemoryCache()

        result = await cache.invalidate("nonexistent")

        assert result is False

    @pytest.mark.asyncio
    async def test_clear(self):
        """Test clearing all entries."""
        cache = MemoryCache()

        await cache.set("key1", "value1")
        await cache.set("key2", "value2")

        await cache.clear()

        assert await cache.get("key1") is None
        assert await cache.get("key2") is None

    @pytest.mark.asyncio
    async def test_size(self):
        """Test size property."""
        cache = MemoryCache()

        assert cache.size == 0

        await cache.set("key1", "value1")
        await cache.set("key2", "value2")

        assert cache.size == 2


class TestMemoryCacheETag:
    """Test ETag functionality in MemoryCache."""

    @pytest.mark.asyncio
    async def test_get_etag(self):
        """Test getting ETag for a key."""
        cache = MemoryCache()

        await cache.set("key1", "value1", etag="etag123")

        etag = await cache.get_etag("key1")

        assert etag == "etag123"

    @pytest.mark.asyncio
    async def test_get_etag_nonexistent(self):
        """Test getting ETag for nonexistent key."""
        cache = MemoryCache()

        etag = await cache.get_etag("nonexistent")

        assert etag is None

    @pytest.mark.asyncio
    async def test_check_etag_match(self):
        """Test checking matching ETag."""
        cache = MemoryCache()

        await cache.set("key1", "value1", etag="etag123")

        result = await cache.check_etag("key1", "etag123")

        assert result is True

    @pytest.mark.asyncio
    async def test_check_etag_no_match(self):
        """Test checking non-matching ETag."""
        cache = MemoryCache()

        await cache.set("key1", "value1", etag="etag123")

        result = await cache.check_etag("key1", "different_etag")

        assert result is False

    @pytest.mark.asyncio
    async def test_check_etag_nonexistent_key(self):
        """Test checking ETag for nonexistent key."""
        cache = MemoryCache()

        result = await cache.check_etag("nonexistent", "etag123")

        assert result is False

    @pytest.mark.asyncio
    async def test_check_etag_expired(self):
        """Test checking ETag for expired entry."""
        cache = MemoryCache()

        await cache.set("key1", "value1", etag="etag123", ttl=1)

        # Wait for expiration
        await asyncio.sleep(1.1)

        result = await cache.check_etag("key1", "etag123")

        assert result is False


class TestMemoryCacheStats:
    """Test cache statistics tracking."""

    @pytest.mark.asyncio
    async def test_stats_hits_and_misses(self):
        """Test tracking hits and misses."""
        cache = MemoryCache()

        await cache.set("key1", "value1")

        # Miss
        await cache.get("nonexistent")
        # Hit
        await cache.get("key1")

        stats = cache.stats

        assert stats.hits == 1
        assert stats.misses == 1

    @pytest.mark.asyncio
    async def test_stats_expirations(self):
        """Test tracking expirations."""
        cache = MemoryCache()

        await cache.set("key1", "value1", ttl=1)

        # Wait for expiration
        await asyncio.sleep(1.1)

        # This should trigger expiration and miss
        await cache.get("key1")

        stats = cache.stats

        assert stats.expirations == 1
        assert stats.misses == 1


class TestMemoryCacheEviction:
    """Test cache eviction."""

    @pytest.mark.asyncio
    async def test_max_size_eviction(self):
        """Test LRU eviction when max size is reached."""
        cache = MemoryCache(max_size=2)

        await cache.set("key1", "value1")
        await cache.set("key2", "value2")

        # This should evict key1
        await cache.set("key3", "value3")

        # key1 should be gone, key2 and key3 should exist
        assert await cache.get("key1") is None
        assert await cache.get("key2") is not None
        assert await cache.get("key3") is not None


class TestMemoryCacheCleanup:
    """Test cleanup of expired entries."""

    @pytest.mark.asyncio
    async def test_cleanup_expired(self):
        """Test cleanup_expired removes expired entries."""
        cache = MemoryCache()

        await cache.set("key1", "value1", ttl=1)
        await cache.set("key2", "value2", ttl=60)

        # Wait for key1 to expire
        await asyncio.sleep(1.1)

        removed = await cache.cleanup_expired()

        assert removed == 1
        assert await cache.get("key1") is None
        assert await cache.get("key2") is not None


class TestMemoryCacheThreadSafety:
    """Test thread safety of cache operations."""

    @pytest.mark.asyncio
    async def test_concurrent_operations(self):
        """Test concurrent set and get operations."""
        cache = MemoryCache()

        async def set_values():
            for i in range(50):
                await cache.set(f"key{i}", f"value{i}")

        async def get_values():
            for i in range(50):
                await cache.get(f"key{i}")

        # Run concurrently
        await asyncio.gather(set_values(), get_values())

        # All values should be present
        assert cache.size == 50

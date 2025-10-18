"""
Redis cache implementation for stock discovery service.
"""

import json
import logging
import pickle
import gzip
import time
from typing import Any, Dict, List, Optional, Union
from datetime import datetime, timedelta

import redis
from redis.exceptions import RedisError, ConnectionError, TimeoutError

from .cache_config import CacheConfig
from .cache_keys import CacheKeys

logger = logging.getLogger(__name__)


class RedisCache:
    """Redis-based cache for stock discovery service."""

    def __init__(self, config: Optional[CacheConfig] = None):
        """
        Initialize Redis cache.

        Args:
            config: Cache configuration (uses defaults if None)
        """
        self.config = config or CacheConfig()
        self._client: Optional[redis.Redis] = None
        self._connection_pool: Optional[redis.ConnectionPool] = None
        self._last_health_check = 0
        self._is_healthy = False

        # Initialize connection
        self._initialize_connection()

    def _initialize_connection(self) -> None:
        """Initialize Redis connection pool."""
        try:
            self._connection_pool = redis.ConnectionPool(
                host=self.config.host,
                port=self.config.port,
                db=self.config.db,
                password=self.config.password,
                decode_responses=self.config.decode_responses,
                socket_connect_timeout=self.config.socket_connect_timeout,
                socket_timeout=self.config.socket_timeout,
                max_connections=self.config.max_connections,
                retry_on_timeout=self.config.retry_on_timeout
            )

            self._client = redis.Redis(connection_pool=self._connection_pool)

            # Test connection
            self._client.ping()
            self._is_healthy = True
            logger.info("Redis cache connection established successfully")

        except Exception as e:
            logger.error(f"Failed to initialize Redis connection: {e}")
            self._is_healthy = False
            self._client = None

    def is_healthy(self) -> bool:
        """Check if Redis connection is healthy."""
        current_time = time.time()

        # Check health periodically
        if current_time - self._last_health_check > self.config.health_check_interval:
            self._check_health()
            self._last_health_check = current_time

        return self._is_healthy

    def _check_health(self) -> None:
        """Perform health check on Redis connection."""
        try:
            if self._client:
                self._client.ping()
                self._is_healthy = True
            else:
                self._is_healthy = False
        except Exception as e:
            logger.warning(f"Redis health check failed: {e}")
            self._is_healthy = False

    def _ensure_connection(self) -> bool:
        """Ensure Redis connection is available."""
        if not self._client or not self.is_healthy():
            logger.info("Attempting to reconnect to Redis...")
            self._initialize_connection()

        return self._is_healthy

    def _serialize_data(self, data: Any) -> bytes:
        """Serialize data for storage in Redis."""
        try:
            # Use pickle for complex objects, JSON for simple ones
            if isinstance(data, (dict, list, str, int, float, bool)) and not isinstance(data, type(None)):
                serialized = json.dumps(data, default=str).encode('utf-8')
            else:
                serialized = pickle.dumps(data)

            # Compress if data is large enough
            if self.config.compression_enabled and len(serialized) > self.config.compression_threshold:
                compressed = gzip.compress(serialized)
                # Add compression marker
                return b'GZIP:' + compressed

            return serialized

        except Exception as e:
            logger.error(f"Error serializing data: {e}")
            raise

    def _deserialize_data(self, data: bytes) -> Any:
        """Deserialize data from Redis."""
        try:
            # Check for compression marker
            if data.startswith(b'GZIP:'):
                data = gzip.decompress(data[5:])

            # Try JSON first, fall back to pickle
            try:
                return json.loads(data.decode('utf-8'))
            except (json.JSONDecodeError, UnicodeDecodeError):
                return pickle.loads(data)

        except Exception as e:
            logger.error(f"Error deserializing data: {e}")
            raise

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if not self._ensure_connection():
            return None

        try:
            data = self._client.get(key)
            if data is None:
                return None

            return self._deserialize_data(data)

        except Exception as e:
            logger.error(f"Error getting key {key} from cache: {e}")
            return None

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache with optional TTL."""
        if not self._ensure_connection():
            return False

        try:
            serialized_data = self._serialize_data(value)

            if ttl:
                success = self._client.setex(key, ttl, serialized_data)
            else:
                success = self._client.set(key, serialized_data)

            return bool(success)

        except Exception as e:
            logger.error(f"Error setting key {key} in cache: {e}")
            return False

    def delete(self, key: str) -> bool:
        """Delete key from cache."""
        if not self._ensure_connection():
            return False

        try:
            result = self._client.delete(key)
            return result > 0

        except Exception as e:
            logger.error(f"Error deleting key {key} from cache: {e}")
            return False

    def delete_pattern(self, pattern: str) -> int:
        """Delete all keys matching pattern."""
        if not self._ensure_connection():
            return 0

        try:
            keys = self._client.keys(pattern)
            if keys:
                return self._client.delete(*keys)
            return 0

        except Exception as e:
            logger.error(f"Error deleting pattern {pattern} from cache: {e}")
            return 0

    def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        if not self._ensure_connection():
            return False

        try:
            return bool(self._client.exists(key))

        except Exception as e:
            logger.error(f"Error checking existence of key {key}: {e}")
            return False

    def get_ttl(self, key: str) -> int:
        """Get TTL for key (-1 if no TTL, -2 if key doesn't exist)."""
        if not self._ensure_connection():
            return -2

        try:
            return self._client.ttl(key)

        except Exception as e:
            logger.error(f"Error getting TTL for key {key}: {e}")
            return -2

    def expire(self, key: str, ttl: int) -> bool:
        """Set TTL for existing key."""
        if not self._ensure_connection():
            return False

        try:
            return bool(self._client.expire(key, ttl))

        except Exception as e:
            logger.error(f"Error setting TTL for key {key}: {e}")
            return False

    def mget(self, keys: List[str]) -> List[Optional[Any]]:
        """Get multiple values from cache."""
        if not self._ensure_connection():
            return [None] * len(keys)

        try:
            data_list = self._client.mget(keys)
            results = []

            for data in data_list:
                if data is None:
                    results.append(None)
                else:
                    try:
                        results.append(self._deserialize_data(data))
                    except Exception as e:
                        logger.error(f"Error deserializing data in mget: {e}")
                        results.append(None)

            return results

        except Exception as e:
            logger.error(f"Error getting multiple keys from cache: {e}")
            return [None] * len(keys)

    def mset(self, mapping: Dict[str, Any], ttl: Optional[int] = None) -> bool:
        """Set multiple key-value pairs."""
        if not self._ensure_connection():
            return False

        try:
            # Serialize all values
            serialized_mapping = {}
            for key, value in mapping.items():
                try:
                    serialized_mapping[key] = self._serialize_data(value)
                except Exception as e:
                    logger.error(f"Error serializing value for key {key}: {e}")
                    return False

            # Use pipeline for atomic operation
            pipe = self._client.pipeline()
            pipe.mset(serialized_mapping)

            # Set TTL for all keys if specified
            if ttl:
                for key in mapping.keys():
                    pipe.expire(key, ttl)

            pipe.execute()
            return True

        except Exception as e:
            logger.error(f"Error setting multiple keys in cache: {e}")
            return False

    def clear_all(self) -> bool:
        """Clear all cache entries with the service prefix."""
        pattern = CacheKeys.pattern_all()
        try:
            deleted_count = self.delete_pattern(pattern)
            logger.info(f"Cleared {deleted_count} cache entries")
            return True

        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
            return False

    def get_cache_info(self) -> Dict[str, Any]:
        """Get cache information and statistics."""
        if not self._ensure_connection():
            return {"status": "disconnected"}

        try:
            info = self._client.info()
            pattern = CacheKeys.pattern_all()
            key_count = len(self._client.keys(pattern))

            return {
                "status": "connected",
                "redis_version": info.get("redis_version"),
                "used_memory": info.get("used_memory"),
                "used_memory_human": info.get("used_memory_human"),
                "connected_clients": info.get("connected_clients"),
                "total_connections_received": info.get("total_connections_received"),
                "total_commands_processed": info.get("total_commands_processed"),
                "keyspace_hits": info.get("keyspace_hits"),
                "keyspace_misses": info.get("keyspace_misses"),
                "service_keys_count": key_count,
                "config": {
                    "host": self.config.host,
                    "port": self.config.port,
                    "db": self.config.db,
                    "compression_enabled": self.config.compression_enabled
                }
            }

        except Exception as e:
            logger.error(f"Error getting cache info: {e}")
            return {"status": "error", "error": str(e)}

    def close(self) -> None:
        """Close Redis connection."""
        try:
            if self._connection_pool:
                self._connection_pool.disconnect()
            self._client = None
            self._connection_pool = None
            self._is_healthy = False
            logger.info("Redis connection closed")

        except Exception as e:
            logger.error(f"Error closing Redis connection: {e}")

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
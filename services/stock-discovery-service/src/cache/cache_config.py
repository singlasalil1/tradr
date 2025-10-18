"""
Cache configuration settings.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class CacheConfig:
    """Redis cache configuration."""

    # Redis connection settings
    host: str = "localhost"
    port: int = 6379
    db: int = 0
    password: Optional[str] = None
    decode_responses: bool = True
    socket_connect_timeout: int = 5
    socket_timeout: int = 5

    # Cache TTL settings (in seconds)
    instrument_details_ttl: int = 86400  # 24 hours - instrument data rarely changes
    market_data_ttl: int = 300           # 5 minutes - market data changes frequently
    search_results_ttl: int = 3600       # 1 hour - search results can be cached longer
    screening_results_ttl: int = 900     # 15 minutes - screening results change with market
    trending_stocks_ttl: int = 600       # 10 minutes - trending data changes often
    batch_market_data_ttl: int = 180     # 3 minutes - batch requests should be shorter

    # Cache key prefixes
    key_prefix: str = "stock_discovery"

    # Performance settings
    max_connections: int = 20
    retry_on_timeout: bool = True
    health_check_interval: int = 30

    # Serialization settings
    compression_enabled: bool = True
    compression_threshold: int = 1024  # Compress data larger than 1KB
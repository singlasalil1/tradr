"""
Cache key management for consistent Redis key naming.
"""

import hashlib
from typing import List, Dict, Any, Optional


class CacheKeys:
    """Utility class for generating consistent cache keys."""

    PREFIX = "stock_discovery"

    @staticmethod
    def instrument_details(symbol: str, provider: Optional[str] = None) -> str:
        """Generate cache key for instrument details."""
        key = f"{CacheKeys.PREFIX}:instrument:{symbol.upper()}"
        if provider:
            key += f":{provider}"
        return key

    @staticmethod
    def market_data(symbol: str, provider: Optional[str] = None) -> str:
        """Generate cache key for market data."""
        key = f"{CacheKeys.PREFIX}:market_data:{symbol.upper()}"
        if provider:
            key += f":{provider}"
        return key

    @staticmethod
    def market_data_batch(symbols: List[str], provider: Optional[str] = None) -> str:
        """Generate cache key for batch market data."""
        # Sort symbols for consistent key generation
        sorted_symbols = sorted([s.upper() for s in symbols])
        symbols_hash = hashlib.md5(":".join(sorted_symbols).encode()).hexdigest()[:8]
        key = f"{CacheKeys.PREFIX}:batch_market_data:{symbols_hash}"
        if provider:
            key += f":{provider}"
        return key

    @staticmethod
    def search_results(query: str, limit: int, provider: Optional[str] = None) -> str:
        """Generate cache key for search results."""
        query_normalized = query.lower().strip()
        key = f"{CacheKeys.PREFIX}:search:{hashlib.md5(query_normalized.encode()).hexdigest()[:8]}:{limit}"
        if provider:
            key += f":{provider}"
        return key

    @staticmethod
    def screening_results(criteria_dict: Dict[str, Any], provider: Optional[str] = None) -> str:
        """Generate cache key for screening results."""
        # Create a consistent hash from criteria
        criteria_str = str(sorted(criteria_dict.items()))
        criteria_hash = hashlib.md5(criteria_str.encode()).hexdigest()[:12]
        key = f"{CacheKeys.PREFIX}:screening:{criteria_hash}"
        if provider:
            key += f":{provider}"
        return key

    @staticmethod
    def trending_stocks(limit: int, min_volume: int, min_change_percent: float, provider: Optional[str] = None) -> str:
        """Generate cache key for trending stocks."""
        key = f"{CacheKeys.PREFIX}:trending:{limit}:{min_volume}:{min_change_percent}"
        if provider:
            key += f":{provider}"
        return key

    @staticmethod
    def provider_status(provider: str) -> str:
        """Generate cache key for provider status."""
        return f"{CacheKeys.PREFIX}:provider_status:{provider}"

    @staticmethod
    def service_stats() -> str:
        """Generate cache key for service statistics."""
        return f"{CacheKeys.PREFIX}:service_stats"

    @staticmethod
    def all_instruments(provider: Optional[str] = None) -> str:
        """Generate cache key for all instruments list."""
        key = f"{CacheKeys.PREFIX}:all_instruments"
        if provider:
            key += f":{provider}"
        return key

    @staticmethod
    def supported_exchanges(provider: Optional[str] = None) -> str:
        """Generate cache key for supported exchanges."""
        key = f"{CacheKeys.PREFIX}:exchanges"
        if provider:
            key += f":{provider}"
        return key

    @staticmethod
    def supported_sectors(provider: Optional[str] = None) -> str:
        """Generate cache key for supported sectors."""
        key = f"{CacheKeys.PREFIX}:sectors"
        if provider:
            key += f":{provider}"
        return key

    @staticmethod
    def pattern_for_symbol(symbol: str) -> str:
        """Generate pattern for deleting all keys related to a symbol."""
        return f"{CacheKeys.PREFIX}:*:{symbol.upper()}*"

    @staticmethod
    def pattern_for_provider(provider: str) -> str:
        """Generate pattern for deleting all keys related to a provider."""
        return f"{CacheKeys.PREFIX}:*:{provider}"

    @staticmethod
    def pattern_all() -> str:
        """Generate pattern for all cache keys."""
        return f"{CacheKeys.PREFIX}:*"
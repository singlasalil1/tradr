"""
Cached data provider wrapper that adds Redis caching to any data provider.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

try:
    from ..interfaces.data_provider_interface import IDataProvider
    from ..models.instrument import (
        Instrument, MarketData, ScreenerCriteria, ScreenerResult,
        InstrumentType, MarketStatus
    )
    from ..cache.redis_cache import RedisCache
    from ..cache.cache_config import CacheConfig
    from ..cache.cache_keys import CacheKeys
except ImportError:
    # Fallback for absolute imports
    from interfaces.data_provider_interface import IDataProvider
    from models.instrument import (
        Instrument, MarketData, ScreenerCriteria, ScreenerResult,
        InstrumentType, MarketStatus
    )
    from cache.redis_cache import RedisCache
    from cache.cache_config import CacheConfig
    from cache.cache_keys import CacheKeys

logger = logging.getLogger(__name__)


class CachedDataProvider(IDataProvider):
    """
    A wrapper that adds Redis caching to any data provider.

    This provider acts as a decorator around an existing provider,
    adding transparent caching for all operations.
    """

    def __init__(
        self,
        provider: IDataProvider,
        cache_config: Optional[CacheConfig] = None,
        enable_cache: bool = True
    ):
        """
        Initialize cached provider.

        Args:
            provider: The underlying data provider to wrap
            cache_config: Redis cache configuration
            enable_cache: Whether to enable caching (useful for testing)
        """
        self.provider = provider
        self.enable_cache = enable_cache

        if self.enable_cache:
            self.cache = RedisCache(cache_config)
        else:
            self.cache = None

        # Cache statistics
        self.stats = {
            'cache_hits': 0,
            'cache_misses': 0,
            'cache_errors': 0,
            'provider_calls': 0
        }

    def get_provider_name(self) -> str:
        """Get the name of the underlying provider."""
        base_name = self.provider.get_provider_name()
        if self.enable_cache:
            return f"Cached {base_name}"
        return base_name

    def is_available(self) -> bool:
        """Check if the underlying provider is available."""
        return self.provider.is_available()

    def get_provider_info(self) -> Dict[str, Any]:
        """Get provider information including cache status."""
        base_info = self.provider.get_provider_info()

        cache_info = {}
        if self.cache:
            cache_info = {
                'cache_enabled': True,
                'cache_healthy': self.cache.is_healthy(),
                'cache_stats': self.stats.copy()
            }

            # Add cache metrics if available
            if self.cache.is_healthy():
                try:
                    cache_metrics = self.cache.get_cache_info()
                    cache_info['cache_metrics'] = cache_metrics
                except Exception as e:
                    logger.warning(f"Could not get cache metrics: {e}")
        else:
            cache_info = {'cache_enabled': False}

        return {
            **base_info,
            'cached_provider': cache_info
        }

    def search_instruments(self, query: str, limit: int = 20) -> List[Instrument]:
        """Search for instruments with caching."""
        if not self.enable_cache or not self.cache or not self.cache.is_healthy():
            self.stats['provider_calls'] += 1
            return self.provider.search_instruments(query, limit)

        # Try cache first
        cache_key = CacheKeys.search_results(query, limit, self.provider.get_provider_name())

        try:
            cached_result = self.cache.get(cache_key)
            if cached_result is not None:
                self.stats['cache_hits'] += 1
                logger.debug(f"Cache hit for search: {query}")
                # Convert cached dicts back to Instrument objects
                return [Instrument.from_dict(item) if isinstance(item, dict) else item
                       for item in cached_result]
        except Exception as e:
            logger.warning(f"Cache error for search {query}: {e}")
            self.stats['cache_errors'] += 1

        # Cache miss - call provider
        self.stats['cache_misses'] += 1
        self.stats['provider_calls'] += 1

        try:
            result = self.provider.search_instruments(query, limit)

            # Cache the result (convert to dicts for JSON serialization)
            try:
                cacheable_result = [item.to_dict() if hasattr(item, 'to_dict') else item
                                 for item in result]
                self.cache.set(
                    cache_key,
                    cacheable_result,
                    ttl=self.cache.config.search_results_ttl
                )
                logger.debug(f"Cached search results for: {query}")
            except Exception as e:
                logger.warning(f"Failed to cache search results for {query}: {e}")
                self.stats['cache_errors'] += 1

            return result

        except Exception as e:
            logger.error(f"Provider error for search {query}: {e}")
            raise

    def get_instrument_details(self, symbol: str) -> Optional[Instrument]:
        """Get instrument details with caching."""
        if not self.enable_cache or not self.cache or not self.cache.is_healthy():
            self.stats['provider_calls'] += 1
            return self.provider.get_instrument_details(symbol)

        # Try cache first
        cache_key = CacheKeys.instrument_details(symbol, self.provider.get_provider_name())

        try:
            cached_result = self.cache.get(cache_key)
            if cached_result is not None:
                self.stats['cache_hits'] += 1
                logger.debug(f"Cache hit for instrument details: {symbol}")
                return Instrument.from_dict(cached_result) if isinstance(cached_result, dict) else cached_result
        except Exception as e:
            logger.warning(f"Cache error for instrument details {symbol}: {e}")
            self.stats['cache_errors'] += 1

        # Cache miss - call provider
        self.stats['cache_misses'] += 1
        self.stats['provider_calls'] += 1

        try:
            result = self.provider.get_instrument_details(symbol)

            if result:
                # Cache the result
                try:
                    cacheable_result = result.to_dict() if hasattr(result, 'to_dict') else result
                    self.cache.set(
                        cache_key,
                        cacheable_result,
                        ttl=self.cache.config.instrument_details_ttl
                    )
                    logger.debug(f"Cached instrument details for: {symbol}")
                except Exception as e:
                    logger.warning(f"Failed to cache instrument details for {symbol}: {e}")
                    self.stats['cache_errors'] += 1

            return result

        except Exception as e:
            logger.error(f"Provider error for instrument details {symbol}: {e}")
            raise

    def get_market_data(self, symbol: str) -> Optional[MarketData]:
        """Get market data with caching."""
        if not self.enable_cache or not self.cache or not self.cache.is_healthy():
            self.stats['provider_calls'] += 1
            return self.provider.get_market_data(symbol)

        # Try cache first
        cache_key = CacheKeys.market_data(symbol, self.provider.get_provider_name())

        try:
            cached_result = self.cache.get(cache_key)
            if cached_result is not None:
                self.stats['cache_hits'] += 1
                logger.debug(f"Cache hit for market data: {symbol}")
                return MarketData.from_dict(cached_result) if isinstance(cached_result, dict) else cached_result
        except Exception as e:
            logger.warning(f"Cache error for market data {symbol}: {e}")
            self.stats['cache_errors'] += 1

        # Cache miss - call provider
        self.stats['cache_misses'] += 1
        self.stats['provider_calls'] += 1

        try:
            result = self.provider.get_market_data(symbol)

            if result:
                # Cache the result with shorter TTL for market data
                try:
                    cacheable_result = result.to_dict() if hasattr(result, 'to_dict') else result
                    self.cache.set(
                        cache_key,
                        cacheable_result,
                        ttl=self.cache.config.market_data_ttl
                    )
                    logger.debug(f"Cached market data for: {symbol}")
                except Exception as e:
                    logger.warning(f"Failed to cache market data for {symbol}: {e}")
                    self.stats['cache_errors'] += 1

            return result

        except Exception as e:
            logger.error(f"Provider error for market data {symbol}: {e}")
            raise

    def get_market_data_batch(self, symbols: List[str]) -> Dict[str, MarketData]:
        """Get batch market data with caching."""
        if not self.enable_cache or not self.cache or not self.cache.is_healthy():
            self.stats['provider_calls'] += 1
            return self.provider.get_market_data_batch(symbols)

        # Try cache first
        cache_key = CacheKeys.market_data_batch(symbols, self.provider.get_provider_name())

        try:
            cached_result = self.cache.get(cache_key)
            if cached_result is not None:
                self.stats['cache_hits'] += 1
                logger.debug(f"Cache hit for batch market data: {len(symbols)} symbols")
                # Convert cached dicts back to MarketData objects
                result = {}
                for symbol, data in cached_result.items():
                    if isinstance(data, dict):
                        result[symbol] = MarketData.from_dict(data)
                    else:
                        result[symbol] = data
                return result
        except Exception as e:
            logger.warning(f"Cache error for batch market data: {e}")
            self.stats['cache_errors'] += 1

        # Cache miss - call provider
        self.stats['cache_misses'] += 1
        self.stats['provider_calls'] += 1

        try:
            result = self.provider.get_market_data_batch(symbols)

            if result:
                # Cache the result
                try:
                    cacheable_result = {}
                    for symbol, data in result.items():
                        cacheable_result[symbol] = data.to_dict() if hasattr(data, 'to_dict') else data

                    self.cache.set(
                        cache_key,
                        cacheable_result,
                        ttl=self.cache.config.batch_market_data_ttl
                    )
                    logger.debug(f"Cached batch market data for {len(symbols)} symbols")
                except Exception as e:
                    logger.warning(f"Failed to cache batch market data: {e}")
                    self.stats['cache_errors'] += 1

            return result

        except Exception as e:
            logger.error(f"Provider error for batch market data: {e}")
            raise

    def screen_stocks(self, criteria: ScreenerCriteria) -> ScreenerResult:
        """Screen stocks with caching."""
        if not self.enable_cache or not self.cache or not self.cache.is_healthy():
            self.stats['provider_calls'] += 1
            return self.provider.screen_stocks(criteria)

        # Try cache first
        cache_key = CacheKeys.screening_results(
            criteria.to_dict(),
            self.provider.get_provider_name()
        )

        try:
            cached_result = self.cache.get(cache_key)
            if cached_result is not None:
                self.stats['cache_hits'] += 1
                logger.debug("Cache hit for screening results")
                return ScreenerResult.from_dict(cached_result) if isinstance(cached_result, dict) else cached_result
        except Exception as e:
            logger.warning(f"Cache error for screening: {e}")
            self.stats['cache_errors'] += 1

        # Cache miss - call provider
        self.stats['cache_misses'] += 1
        self.stats['provider_calls'] += 1

        try:
            result = self.provider.screen_stocks(criteria)

            # Cache the result
            try:
                cacheable_result = result.to_dict() if hasattr(result, 'to_dict') else result
                self.cache.set(
                    cache_key,
                    cacheable_result,
                    ttl=self.cache.config.screening_results_ttl
                )
                logger.debug("Cached screening results")
            except Exception as e:
                logger.warning(f"Failed to cache screening results: {e}")
                self.stats['cache_errors'] += 1

            return result

        except Exception as e:
            logger.error(f"Provider error for screening: {e}")
            raise

    def get_all_instruments(self, instrument_type: Optional[str] = None) -> List[Instrument]:
        """Get all instruments with caching."""
        if not self.enable_cache or not self.cache or not self.cache.is_healthy():
            self.stats['provider_calls'] += 1
            return self.provider.get_all_instruments(instrument_type)

        # Try cache first
        cache_key = CacheKeys.all_instruments(self.provider.get_provider_name())
        if instrument_type:
            cache_key += f":{instrument_type}"

        try:
            cached_result = self.cache.get(cache_key)
            if cached_result is not None:
                self.stats['cache_hits'] += 1
                logger.debug("Cache hit for all instruments")
                return [Instrument.from_dict(item) if isinstance(item, dict) else item
                       for item in cached_result]
        except Exception as e:
            logger.warning(f"Cache error for all instruments: {e}")
            self.stats['cache_errors'] += 1

        # Cache miss - call provider
        self.stats['cache_misses'] += 1
        self.stats['provider_calls'] += 1

        try:
            result = self.provider.get_all_instruments(instrument_type)

            # Cache the result
            try:
                cacheable_result = [item.to_dict() if hasattr(item, 'to_dict') else item
                                 for item in result]
                self.cache.set(
                    cache_key,
                    cacheable_result,
                    ttl=self.cache.config.instrument_details_ttl  # Long TTL for complete lists
                )
                logger.debug("Cached all instruments")
            except Exception as e:
                logger.warning(f"Failed to cache all instruments: {e}")
                self.stats['cache_errors'] += 1

            return result

        except Exception as e:
            logger.error(f"Provider error for all instruments: {e}")
            raise

    def get_supported_exchanges(self) -> List[str]:
        """Get supported exchanges with caching."""
        if not self.enable_cache or not self.cache or not self.cache.is_healthy():
            return self.provider.get_supported_exchanges()

        # Try cache first
        cache_key = CacheKeys.supported_exchanges(self.provider.get_provider_name())

        try:
            cached_result = self.cache.get(cache_key)
            if cached_result is not None:
                self.stats['cache_hits'] += 1
                return cached_result
        except Exception as e:
            logger.warning(f"Cache error for supported exchanges: {e}")
            self.stats['cache_errors'] += 1

        # Cache miss - call provider
        self.stats['cache_misses'] += 1

        try:
            result = self.provider.get_supported_exchanges()

            # Cache the result (long TTL since exchanges rarely change)
            try:
                self.cache.set(cache_key, result, ttl=86400)  # 24 hours
            except Exception as e:
                logger.warning(f"Failed to cache supported exchanges: {e}")
                self.stats['cache_errors'] += 1

            return result

        except Exception as e:
            logger.error(f"Provider error for supported exchanges: {e}")
            raise

    def get_supported_sectors(self) -> List[str]:
        """Get supported sectors with caching."""
        if not self.enable_cache or not self.cache or not self.cache.is_healthy():
            return self.provider.get_supported_sectors()

        # Try cache first
        cache_key = CacheKeys.supported_sectors(self.provider.get_provider_name())

        try:
            cached_result = self.cache.get(cache_key)
            if cached_result is not None:
                self.stats['cache_hits'] += 1
                return cached_result
        except Exception as e:
            logger.warning(f"Cache error for supported sectors: {e}")
            self.stats['cache_errors'] += 1

        # Cache miss - call provider
        self.stats['cache_misses'] += 1

        try:
            result = self.provider.get_supported_sectors()

            # Cache the result (long TTL since sectors rarely change)
            try:
                self.cache.set(cache_key, result, ttl=86400)  # 24 hours
            except Exception as e:
                logger.warning(f"Failed to cache supported sectors: {e}")
                self.stats['cache_errors'] += 1

            return result

        except Exception as e:
            logger.error(f"Provider error for supported sectors: {e}")
            raise

    def clear_cache_for_symbol(self, symbol: str) -> int:
        """Clear all cached data for a specific symbol."""
        if not self.cache:
            return 0

        pattern = CacheKeys.pattern_for_symbol(symbol)
        return self.cache.delete_pattern(pattern)

    def clear_all_cache(self) -> bool:
        """Clear all cached data."""
        if not self.cache:
            return False

        return self.cache.clear_all()

    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        stats = self.stats.copy()

        if self.cache:
            try:
                cache_info = self.cache.get_cache_info()
                stats['cache_info'] = cache_info
            except Exception as e:
                stats['cache_error'] = str(e)

        # Calculate hit rate
        total_requests = stats['cache_hits'] + stats['cache_misses']
        if total_requests > 0:
            stats['hit_rate'] = (stats['cache_hits'] / total_requests) * 100
        else:
            stats['hit_rate'] = 0

        return stats
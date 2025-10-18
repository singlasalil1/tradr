"""
Main stock discovery service that coordinates multiple data providers.
"""

import logging
from typing import List, Dict, Any, Optional, Set
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

try:
    from ..interfaces.data_provider_interface import IDataProvider
    from ..models.instrument import (
        Instrument, MarketData, ScreenerCriteria, ScreenerResult,
        InstrumentType, MarketStatus
    )
    from ..cache.cache_config import CacheConfig
    from .cached_provider import CachedDataProvider
except ImportError:
    # Fallback for absolute imports
    from interfaces.data_provider_interface import IDataProvider
    from models.instrument import (
        Instrument, MarketData, ScreenerCriteria, ScreenerResult,
        InstrumentType, MarketStatus
    )
    from cache.cache_config import CacheConfig
    from services.cached_provider import CachedDataProvider

logger = logging.getLogger(__name__)


class StockDiscoveryService:
    """Main service for stock discovery and screening."""

    def __init__(self, max_workers: int = 3, enable_redis_cache: bool = True, cache_config: Optional[CacheConfig] = None):
        """
        Initialize the stock discovery service.

        Args:
            max_workers: Maximum number of worker threads for parallel processing
            enable_redis_cache: Whether to enable Redis caching for providers
            cache_config: Redis cache configuration
        """
        self._providers: Dict[str, IDataProvider] = {}
        self._default_provider: Optional[str] = None
        self._max_workers = max_workers
        self._enable_redis_cache = enable_redis_cache
        self._cache_config = cache_config or CacheConfig()

        # Keep legacy in-memory cache for compatibility
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._cache_ttl = 300  # 5 minutes cache TTL
        self._stats = {
            'total_searches': 0,
            'total_screens': 0,
            'cache_hits': 0,
            'cache_misses': 0,
            'provider_errors': 0,
            'redis_cache_enabled': enable_redis_cache
        }

    def add_provider(self, name: str, provider: IDataProvider, is_default: bool = False) -> None:
        """
        Add a data provider to the service.

        Args:
            name: Provider name
            provider: Data provider instance
            is_default: Whether this should be the default provider
        """
        if not name or not name.strip():
            raise ValueError("Provider name cannot be empty")

        if not provider:
            raise ValueError("Provider cannot be None")

        # Wrap provider with caching if enabled
        if self._enable_redis_cache:
            try:
                cached_provider = CachedDataProvider(
                    provider=provider,
                    cache_config=self._cache_config,
                    enable_cache=True
                )
                self._providers[name.lower()] = cached_provider
                logger.info(f"Added cached provider: {name} (default: {is_default})")
            except Exception as e:
                logger.warning(f"Failed to enable caching for provider {name}: {e}")
                self._providers[name.lower()] = provider
                logger.info(f"Added provider without cache: {name} (default: {is_default})")
        else:
            self._providers[name.lower()] = provider
            logger.info(f"Added provider: {name} (default: {is_default})")

        if is_default or not self._default_provider:
            self._default_provider = name.lower()

    def remove_provider(self, name: str) -> bool:
        """
        Remove a data provider from the service.

        Args:
            name: Provider name to remove

        Returns:
            True if provider was removed, False if not found
        """
        name = name.lower()
        if name in self._providers:
            self._providers.pop(name)

            # Update default provider if needed
            if self._default_provider == name:
                self._default_provider = next(iter(self._providers.keys()), None)

            logger.info(f"Removed provider: {name}")
            return True

        return False

    def set_default_provider(self, name: str) -> bool:
        """
        Set the default data provider.

        Args:
            name: Provider name

        Returns:
            True if set successfully, False if provider not found
        """
        name = name.lower()
        if name in self._providers:
            self._default_provider = name
            logger.info(f"Set default provider: {name}")
            return True

        return False

    def get_available_providers(self) -> List[str]:
        """Get list of available provider names."""
        return list(self._providers.keys())

    def get_provider_status(self) -> Dict[str, Dict[str, Any]]:
        """Get status of all providers."""
        status = {}
        for name, provider in self._providers.items():
            try:
                provider_info = provider.get_provider_info()
                provider_info['is_default'] = (name == self._default_provider)
                status[name] = provider_info
            except Exception as e:
                status[name] = {
                    'name': provider.get_provider_name(),
                    'available': False,
                    'error': str(e),
                    'is_default': (name == self._default_provider)
                }

        return status

    def search_instruments(
        self,
        query: str,
        limit: int = 20,
        provider: Optional[str] = None,
        use_cache: bool = True
    ) -> List[Instrument]:
        """
        Search for instruments across providers.

        Args:
            query: Search query
            limit: Maximum results per provider
            provider: Specific provider to use (None for default)
            use_cache: Whether to use caching

        Returns:
            List of matching instruments
        """
        self._stats['total_searches'] += 1

        cache_key = f"search_{query}_{limit}_{provider}"
        if use_cache and self._is_cached(cache_key):
            self._stats['cache_hits'] += 1
            return self._get_cached(cache_key)

        self._stats['cache_misses'] += 1

        try:
            if provider:
                # Use specific provider
                provider_name = provider.lower()
                if provider_name not in self._providers:
                    raise ValueError(f"Provider '{provider}' not found")

                data_provider = self._providers[provider_name]
                results = data_provider.search_instruments(query, limit)

            else:
                # Use default provider or merge from all
                if self._default_provider and self._default_provider in self._providers:
                    data_provider = self._providers[self._default_provider]
                    results = data_provider.search_instruments(query, limit)
                else:
                    # Merge results from all available providers
                    results = self._search_instruments_all_providers(query, limit)

            # Cache results
            if use_cache:
                self._cache_result(cache_key, results)

            logger.info(f"Found {len(results)} instruments for query: {query}")
            return results

        except Exception as e:
            self._stats['provider_errors'] += 1
            logger.error(f"Error searching instruments: {e}")
            return []

    def get_instrument_details(
        self,
        symbol: str,
        provider: Optional[str] = None,
        use_cache: bool = True
    ) -> Optional[Instrument]:
        """
        Get detailed information for a specific instrument.

        Args:
            symbol: Instrument symbol
            provider: Specific provider to use
            use_cache: Whether to use caching

        Returns:
            Instrument details or None
        """
        cache_key = f"details_{symbol}_{provider}"
        if use_cache and self._is_cached(cache_key):
            self._stats['cache_hits'] += 1
            return self._get_cached(cache_key)

        self._stats['cache_misses'] += 1

        try:
            if provider:
                provider_name = provider.lower()
                if provider_name not in self._providers:
                    raise ValueError(f"Provider '{provider}' not found")
                data_provider = self._providers[provider_name]
            else:
                data_provider = self._get_default_provider()

            result = data_provider.get_instrument_details(symbol)

            if use_cache:
                self._cache_result(cache_key, result)

            return result

        except Exception as e:
            self._stats['provider_errors'] += 1
            logger.error(f"Error getting instrument details for {symbol}: {e}")
            return None

    def get_market_data(
        self,
        symbol: str,
        provider: Optional[str] = None,
        use_cache: bool = True
    ) -> Optional[MarketData]:
        """
        Get current market data for an instrument.

        Args:
            symbol: Instrument symbol
            provider: Specific provider to use
            use_cache: Whether to use caching

        Returns:
            Market data or None
        """
        cache_key = f"market_data_{symbol}_{provider}"
        if use_cache and self._is_cached(cache_key, ttl=60):  # Short cache for market data
            self._stats['cache_hits'] += 1
            return self._get_cached(cache_key)

        self._stats['cache_misses'] += 1

        try:
            if provider:
                provider_name = provider.lower()
                if provider_name not in self._providers:
                    raise ValueError(f"Provider '{provider}' not found")
                data_provider = self._providers[provider_name]
            else:
                data_provider = self._get_default_provider()

            result = data_provider.get_market_data(symbol)

            if use_cache:
                self._cache_result(cache_key, result)

            return result

        except Exception as e:
            self._stats['provider_errors'] += 1
            logger.error(f"Error getting market data for {symbol}: {e}")
            return None

    def get_market_data_batch(
        self,
        symbols: List[str],
        provider: Optional[str] = None,
        use_parallel: bool = True
    ) -> Dict[str, MarketData]:
        """
        Get market data for multiple instruments.

        Args:
            symbols: List of symbols
            provider: Specific provider to use
            use_parallel: Whether to use parallel processing

        Returns:
            Dictionary mapping symbols to market data
        """
        try:
            if provider:
                provider_name = provider.lower()
                if provider_name not in self._providers:
                    raise ValueError(f"Provider '{provider}' not found")
                data_provider = self._providers[provider_name]
            else:
                data_provider = self._get_default_provider()

            if use_parallel and len(symbols) > 5:
                return self._get_market_data_parallel(symbols, data_provider)
            else:
                return data_provider.get_market_data_batch(symbols)

        except Exception as e:
            self._stats['provider_errors'] += 1
            logger.error(f"Error getting batch market data: {e}")
            return {}

    def screen_stocks(
        self,
        criteria: ScreenerCriteria,
        provider: Optional[str] = None,
        use_cache: bool = True
    ) -> ScreenerResult:
        """
        Screen stocks based on criteria.

        Args:
            criteria: Screening criteria
            provider: Specific provider to use
            use_cache: Whether to use caching

        Returns:
            Screening results
        """
        self._stats['total_screens'] += 1

        cache_key = f"screen_{hash(str(criteria.to_dict()))}_{provider}"
        if use_cache and self._is_cached(cache_key, ttl=60):  # Short cache for screening
            self._stats['cache_hits'] += 1
            return self._get_cached(cache_key)

        self._stats['cache_misses'] += 1

        try:
            if provider:
                provider_name = provider.lower()
                if provider_name not in self._providers:
                    raise ValueError(f"Provider '{provider}' not found")
                data_provider = self._providers[provider_name]
            else:
                data_provider = self._get_default_provider()

            result = data_provider.screen_stocks(criteria)

            if use_cache:
                self._cache_result(cache_key, result)

            logger.info(f"Screened {result.total_matches} stocks matching criteria")
            return result

        except Exception as e:
            self._stats['provider_errors'] += 1
            logger.error(f"Error screening stocks: {e}")
            return ScreenerResult(
                instruments=[],
                market_data={},
                criteria=criteria,
                total_matches=0,
                execution_time_ms=0
            )

    def discover_trending_stocks(
        self,
        limit: int = 50,
        min_volume: int = 1000000,
        min_change_percent: float = 2.0
    ) -> ScreenerResult:
        """
        Discover trending stocks with high volume and price movement.

        Args:
            limit: Maximum number of results
            min_volume: Minimum volume threshold
            min_change_percent: Minimum price change percentage

        Returns:
            Trending stocks results
        """
        criteria = ScreenerCriteria(
            min_volume=min_volume,
            min_change_percent=min_change_percent,
            exclude_otc=True,
            limit=limit
        )

        return self.screen_stocks(criteria)

    def discover_high_volume_stocks(
        self,
        limit: int = 50,
        min_volume: int = 5000000
    ) -> ScreenerResult:
        """
        Discover stocks with high trading volume.

        Args:
            limit: Maximum number of results
            min_volume: Minimum volume threshold

        Returns:
            High volume stocks results
        """
        criteria = ScreenerCriteria(
            min_volume=min_volume,
            exclude_otc=True,
            limit=limit
        )

        return self.screen_stocks(criteria)

    def discover_sector_stocks(
        self,
        sector: str,
        limit: int = 50,
        min_market_cap: Optional[float] = None
    ) -> ScreenerResult:
        """
        Discover stocks in a specific sector.

        Args:
            sector: Sector name
            limit: Maximum number of results
            min_market_cap: Minimum market cap (optional)

        Returns:
            Sector stocks results
        """
        criteria = ScreenerCriteria(
            sectors=[sector],
            min_market_cap=min_market_cap,
            exclude_otc=True,
            limit=limit
        )

        return self.screen_stocks(criteria)

    def get_service_stats(self) -> Dict[str, Any]:
        """Get service statistics including Redis cache stats."""
        stats = {
            **self._stats,
            'total_providers': len(self._providers),
            'default_provider': self._default_provider,
            'legacy_cache_size': len(self._cache),
            'cache_hit_rate': (
                self._stats['cache_hits'] / max(self._stats['cache_hits'] + self._stats['cache_misses'], 1) * 100
            )
        }

        # Add Redis cache stats from providers
        if self._enable_redis_cache:
            redis_stats = {}
            for name, provider in self._providers.items():
                if isinstance(provider, CachedDataProvider):
                    try:
                        provider_stats = provider.get_cache_stats()
                        redis_stats[name] = provider_stats
                    except Exception as e:
                        redis_stats[name] = {'error': str(e)}

            stats['redis_cache_stats'] = redis_stats

        return stats

    def clear_cache(self) -> None:
        """Clear both legacy and Redis cache."""
        # Clear legacy in-memory cache
        self._cache.clear()
        logger.info("Legacy cache cleared")

        # Clear Redis cache for all providers
        if self._enable_redis_cache:
            for name, provider in self._providers.items():
                if isinstance(provider, CachedDataProvider):
                    try:
                        success = provider.clear_all_cache()
                        if success:
                            logger.info(f"Redis cache cleared for provider: {name}")
                        else:
                            logger.warning(f"Failed to clear Redis cache for provider: {name}")
                    except Exception as e:
                        logger.error(f"Error clearing Redis cache for provider {name}: {e}")

    def clear_cache_for_symbol(self, symbol: str) -> int:
        """Clear cache for a specific symbol across all providers."""
        total_cleared = 0

        if self._enable_redis_cache:
            for name, provider in self._providers.items():
                if isinstance(provider, CachedDataProvider):
                    try:
                        cleared = provider.clear_cache_for_symbol(symbol)
                        total_cleared += cleared
                        logger.info(f"Cleared {cleared} cache entries for {symbol} in provider {name}")
                    except Exception as e:
                        logger.error(f"Error clearing cache for symbol {symbol} in provider {name}: {e}")

        return total_cleared

    # Private methods

    def _get_default_provider(self) -> IDataProvider:
        """Get the default data provider."""
        if not self._default_provider or self._default_provider not in self._providers:
            if self._providers:
                self._default_provider = next(iter(self._providers.keys()))
            else:
                raise ValueError("No data providers available")

        return self._providers[self._default_provider]

    def _search_instruments_all_providers(self, query: str, limit: int) -> List[Instrument]:
        """Search instruments across all providers and merge results."""
        all_results = []
        seen_symbols = set()

        # Use ThreadPoolExecutor for parallel provider calls
        with ThreadPoolExecutor(max_workers=min(len(self._providers), self._max_workers)) as executor:
            futures = {
                executor.submit(provider.search_instruments, query, limit): name
                for name, provider in self._providers.items()
            }

            for future in as_completed(futures):
                provider_name = futures[future]
                try:
                    results = future.result(timeout=30)
                    for instrument in results:
                        if instrument.symbol not in seen_symbols:
                            all_results.append(instrument)
                            seen_symbols.add(instrument.symbol)
                except Exception as e:
                    logger.error(f"Error from provider {provider_name}: {e}")

        return all_results[:limit]

    def _get_market_data_parallel(self, symbols: List[str], provider: IDataProvider) -> Dict[str, MarketData]:
        """Get market data in parallel for multiple symbols."""
        market_data = {}

        with ThreadPoolExecutor(max_workers=self._max_workers) as executor:
            futures = {
                executor.submit(provider.get_market_data, symbol): symbol
                for symbol in symbols
            }

            for future in as_completed(futures):
                symbol = futures[future]
                try:
                    data = future.result(timeout=30)
                    if data:
                        market_data[symbol] = data
                except Exception as e:
                    logger.error(f"Error getting market data for {symbol}: {e}")

        return market_data

    def _is_cached(self, key: str, ttl: Optional[int] = None) -> bool:
        """Check if result is cached and not expired."""
        if key not in self._cache:
            return False

        cache_time = self._cache[key]['timestamp']
        max_age = ttl or self._cache_ttl
        return (time.time() - cache_time) < max_age

    def _get_cached(self, key: str) -> Any:
        """Get cached result."""
        return self._cache[key]['data']

    def _cache_result(self, key: str, data: Any) -> None:
        """Cache a result with timestamp."""
        self._cache[key] = {
            'data': data,
            'timestamp': time.time()
        }

        # Simple cache cleanup - remove oldest entries if cache gets too large
        if len(self._cache) > 1000:
            oldest_keys = sorted(
                self._cache.keys(),
                key=lambda k: self._cache[k]['timestamp']
            )[:100]  # Remove 100 oldest entries

            for old_key in oldest_keys:
                self._cache.pop(old_key, None)
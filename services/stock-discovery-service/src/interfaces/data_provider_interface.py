"""
Interface for stock data providers.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
try:
    from ..models.instrument import Instrument, MarketData, ScreenerCriteria, ScreenerResult
except ImportError:
    # Fallback for absolute imports
    from models.instrument import Instrument, MarketData, ScreenerCriteria, ScreenerResult


class IDataProvider(ABC):
    """Interface for stock data providers."""

    @abstractmethod
    def get_provider_name(self) -> str:
        """Get the name of the data provider."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if the data provider is available."""
        pass

    @abstractmethod
    def search_instruments(self, query: str, limit: int = 20) -> List[Instrument]:
        """
        Search for instruments by name or symbol.

        Args:
            query: Search query (symbol or company name)
            limit: Maximum number of results to return

        Returns:
            List of matching instruments
        """
        pass

    @abstractmethod
    def get_instrument_details(self, symbol: str) -> Optional[Instrument]:
        """
        Get detailed information for a specific instrument.

        Args:
            symbol: Instrument symbol

        Returns:
            Instrument details or None if not found
        """
        pass

    @abstractmethod
    def get_market_data(self, symbol: str) -> Optional[MarketData]:
        """
        Get current market data for an instrument.

        Args:
            symbol: Instrument symbol

        Returns:
            Current market data or None if not found
        """
        pass

    @abstractmethod
    def get_market_data_batch(self, symbols: List[str]) -> Dict[str, MarketData]:
        """
        Get market data for multiple instruments.

        Args:
            symbols: List of instrument symbols

        Returns:
            Dictionary mapping symbols to market data
        """
        pass

    @abstractmethod
    def screen_stocks(self, criteria: ScreenerCriteria) -> ScreenerResult:
        """
        Screen stocks based on criteria.

        Args:
            criteria: Screening criteria

        Returns:
            Screening results
        """
        pass

    @abstractmethod
    def get_all_instruments(self, instrument_type: Optional[str] = None) -> List[Instrument]:
        """
        Get all available instruments.

        Args:
            instrument_type: Filter by instrument type (optional)

        Returns:
            List of all instruments
        """
        pass

    @abstractmethod
    def get_supported_exchanges(self) -> List[str]:
        """
        Get list of supported exchanges.

        Returns:
            List of exchange codes
        """
        pass

    @abstractmethod
    def get_supported_sectors(self) -> List[str]:
        """
        Get list of supported sectors.

        Returns:
            List of sector names
        """
        pass

    def validate_symbol(self, symbol: str) -> bool:
        """
        Validate if a symbol exists.

        Args:
            symbol: Symbol to validate

        Returns:
            True if symbol exists, False otherwise
        """
        try:
            instrument = self.get_instrument_details(symbol)
            return instrument is not None
        except Exception:
            return False

    def get_provider_info(self) -> Dict[str, Any]:
        """
        Get information about the provider.

        Returns:
            Provider information dictionary
        """
        return {
            'name': self.get_provider_name(),
            'available': self.is_available(),
            'supported_exchanges': self.get_supported_exchanges(),
            'supported_sectors': self.get_supported_sectors()
        }


class IDataProviderFactory(ABC):
    """Factory interface for creating data providers."""

    @abstractmethod
    def create_provider(self, provider_name: str, config: Dict[str, Any]) -> IDataProvider:
        """
        Create a data provider instance.

        Args:
            provider_name: Name of the provider to create
            config: Provider configuration

        Returns:
            Data provider instance
        """
        pass

    @abstractmethod
    def get_available_providers(self) -> List[str]:
        """
        Get list of available provider names.

        Returns:
            List of provider names
        """
        pass
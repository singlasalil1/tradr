"""
Alpha Vantage data provider implementation.
"""

import requests
import time
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from ..interfaces.data_provider_interface import IDataProvider
from ..models.instrument import (
    Instrument, MarketData, ScreenerCriteria, ScreenerResult,
    InstrumentType, MarketStatus
)

logger = logging.getLogger(__name__)


class AlphaVantageProvider(IDataProvider):
    """Alpha Vantage data provider implementation."""

    def __init__(self, api_key: str, base_url: str = "https://www.alphavantage.co/query"):
        """
        Initialize Alpha Vantage provider.

        Args:
            api_key: Alpha Vantage API key
            base_url: Base URL for Alpha Vantage API
        """
        self.api_key = api_key
        self.base_url = base_url
        self.session = requests.Session()
        self.rate_limit_delay = 0.2  # 200ms between requests (5 calls per second)
        self.last_request_time = 0

    def get_provider_name(self) -> str:
        """Get the name of the data provider."""
        return "Alpha Vantage"

    def is_available(self) -> bool:
        """Check if the data provider is available."""
        try:
            # Test with a simple API call
            response = self._make_request("GLOBAL_QUOTE", {"symbol": "AAPL"})
            return "Global Quote" in response or "Error Message" not in response
        except Exception as e:
            logger.error(f"Alpha Vantage availability check failed: {e}")
            return False

    def _make_request(self, function: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Make API request with rate limiting."""
        # Rate limiting
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - time_since_last)

        params.update({
            "function": function,
            "apikey": self.api_key
        })

        try:
            response = self.session.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            # Check for API errors
            if "Error Message" in data:
                raise Exception(f"Alpha Vantage API error: {data['Error Message']}")
            if "Note" in data:
                logger.warning(f"Alpha Vantage API note: {data['Note']}")

            self.last_request_time = time.time()
            return data

        except requests.exceptions.RequestException as e:
            logger.error(f"Alpha Vantage API request failed: {e}")
            raise

    def search_instruments(self, query: str, limit: int = 20) -> List[Instrument]:
        """Search for instruments by name or symbol."""
        try:
            response = self._make_request("SYMBOL_SEARCH", {"keywords": query})

            instruments = []
            if "bestMatches" in response:
                for match in response["bestMatches"][:limit]:
                    symbol = match.get("1. symbol", "")
                    name = match.get("2. name", "")
                    instrument_type = self._map_instrument_type(match.get("3. type", "Equity"))
                    region = match.get("4. region", "")
                    market_open = match.get("5. marketOpen", "")
                    market_close = match.get("6. marketClose", "")
                    timezone = match.get("7. timezone", "")
                    currency = match.get("8. currency", "USD")
                    match_score = match.get("9. matchScore", "0")

                    instrument = Instrument(
                        symbol=symbol,
                        name=name,
                        exchange="",  # Alpha Vantage doesn't provide exchange directly
                        instrument_type=instrument_type,
                        currency=currency,
                        country=self._map_region_to_country(region),
                        metadata={
                            "region": region,
                            "market_open": market_open,
                            "market_close": market_close,
                            "timezone": timezone,
                            "match_score": float(match_score)
                        }
                    )
                    instruments.append(instrument)

            return instruments

        except Exception as e:
            logger.error(f"Error searching instruments: {e}")
            return []

    def get_instrument_details(self, symbol: str) -> Optional[Instrument]:
        """Get detailed information for a specific instrument."""
        try:
            # Try to get basic info from search first
            search_results = self.search_instruments(symbol, limit=1)
            if search_results and search_results[0].symbol == symbol.upper():
                return search_results[0]

            # Fallback: create basic instrument from symbol
            return Instrument(
                symbol=symbol.upper(),
                name=symbol.upper(),
                exchange="",
                instrument_type=InstrumentType.STOCK,
                currency="USD",
                country="US"
            )

        except Exception as e:
            logger.error(f"Error getting instrument details for {symbol}: {e}")
            return None

    def get_market_data(self, symbol: str) -> Optional[MarketData]:
        """Get current market data for an instrument."""
        try:
            response = self._make_request("GLOBAL_QUOTE", {"symbol": symbol})

            if "Global Quote" in response:
                quote = response["Global Quote"]

                price = float(quote.get("05. price", 0))
                previous_close = float(quote.get("08. previous close", 0))
                change = float(quote.get("09. change", 0))
                change_percent_str = quote.get("10. change percent", "0%").replace("%", "")
                change_percent = float(change_percent_str)

                market_data = MarketData(
                    symbol=symbol.upper(),
                    price=price,
                    open_price=float(quote.get("02. open", 0)),
                    high_price=float(quote.get("03. high", 0)),
                    low_price=float(quote.get("04. low", 0)),
                    volume=int(quote.get("06. volume", 0)),
                    previous_close=previous_close,
                    change=change,
                    change_percent=change_percent,
                    market_status=MarketStatus.CLOSED,  # Alpha Vantage doesn't provide real-time status
                    timestamp=datetime.now()
                )

                return market_data

        except Exception as e:
            logger.error(f"Error getting market data for {symbol}: {e}")

        return None

    def get_market_data_batch(self, symbols: List[str]) -> Dict[str, MarketData]:
        """Get market data for multiple instruments."""
        market_data = {}

        for symbol in symbols:
            try:
                data = self.get_market_data(symbol)
                if data:
                    market_data[symbol] = data

                # Rate limiting between batch requests
                time.sleep(self.rate_limit_delay)

            except Exception as e:
                logger.error(f"Error getting market data for {symbol} in batch: {e}")
                continue

        return market_data

    def screen_stocks(self, criteria: ScreenerCriteria) -> ScreenerResult:
        """Screen stocks based on criteria."""
        start_time = time.time()

        # Alpha Vantage doesn't have a native screener, so we'll implement basic filtering
        # This is a simplified implementation - in production, you'd use a proper screener API

        try:
            # For demo purposes, get some popular stocks and filter them
            popular_symbols = [
                "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "META", "NVDA", "NFLX",
                "ADBE", "CRM", "PYPL", "INTC", "AMD", "QCOM", "AVGO", "TXN",
                "ORCL", "IBM", "CSCO", "UBER", "LYFT", "SNAP", "TWTR", "ZOOM"
            ]

            # Limit symbols based on criteria limit
            symbols_to_check = popular_symbols[:min(len(popular_symbols), criteria.limit)]

            # Get market data for symbols
            market_data = self.get_market_data_batch(symbols_to_check)

            # Get instrument details
            instruments = []
            filtered_market_data = {}

            for symbol in symbols_to_check:
                instrument = self.get_instrument_details(symbol)
                if instrument and symbol in market_data:
                    data = market_data[symbol]

                    # Apply filtering criteria
                    if self._matches_criteria(instrument, data, criteria):
                        instruments.append(instrument)
                        filtered_market_data[symbol] = data

                time.sleep(self.rate_limit_delay)  # Rate limiting

            execution_time = (time.time() - start_time) * 1000

            return ScreenerResult(
                instruments=instruments,
                market_data=filtered_market_data,
                criteria=criteria,
                total_matches=len(instruments),
                execution_time_ms=execution_time
            )

        except Exception as e:
            logger.error(f"Error screening stocks: {e}")
            return ScreenerResult(
                instruments=[],
                market_data={},
                criteria=criteria,
                total_matches=0,
                execution_time_ms=(time.time() - start_time) * 1000
            )

    def get_all_instruments(self, instrument_type: Optional[str] = None) -> List[Instrument]:
        """Get all available instruments."""
        # Alpha Vantage doesn't provide a comprehensive list endpoint
        # This would need to be implemented with a database or different API
        logger.warning("get_all_instruments not fully implemented for Alpha Vantage")
        return []

    def get_supported_exchanges(self) -> List[str]:
        """Get list of supported exchanges."""
        return [
            "NASDAQ", "NYSE", "AMEX", "OTC", "TSX", "LSE", "FRA", "ETR",
            "PAR", "AMS", "BRU", "SWX", "MIL", "MCE", "WBO", "STU"
        ]

    def get_supported_sectors(self) -> List[str]:
        """Get list of supported sectors."""
        return [
            "Technology", "Healthcare", "Financial Services", "Consumer Cyclical",
            "Communication Services", "Industrials", "Consumer Defensive",
            "Energy", "Utilities", "Real Estate", "Basic Materials"
        ]

    def _map_instrument_type(self, av_type: str) -> InstrumentType:
        """Map Alpha Vantage instrument type to our enum."""
        type_mapping = {
            "Equity": InstrumentType.STOCK,
            "ETF": InstrumentType.ETF,
            "Mutual Fund": InstrumentType.MUTUAL_FUND,
            "Bond": InstrumentType.BOND,
            "Option": InstrumentType.OPTION,
            "Future": InstrumentType.FUTURE,
            "Cryptocurrency": InstrumentType.CRYPTO
        }
        return type_mapping.get(av_type, InstrumentType.STOCK)

    def _map_region_to_country(self, region: str) -> str:
        """Map Alpha Vantage region to country code."""
        region_mapping = {
            "United States": "US",
            "Canada": "CA",
            "United Kingdom": "GB",
            "Germany": "DE",
            "France": "FR",
            "Japan": "JP",
            "China": "CN",
            "Hong Kong": "HK",
            "Australia": "AU"
        }
        return region_mapping.get(region, "US")

    def _matches_criteria(self, instrument: Instrument, data: MarketData, criteria: ScreenerCriteria) -> bool:
        """Check if instrument matches screening criteria."""
        # Price filters
        if criteria.min_price is not None and data.price < criteria.min_price:
            return False
        if criteria.max_price is not None and data.price > criteria.max_price:
            return False

        # Volume filters
        if criteria.min_volume is not None and data.volume and data.volume < criteria.min_volume:
            return False
        if criteria.max_volume is not None and data.volume and data.volume > criteria.max_volume:
            return False

        # Change filters
        if criteria.min_change_percent is not None and data.change_percent and data.change_percent < criteria.min_change_percent:
            return False
        if criteria.max_change_percent is not None and data.change_percent and data.change_percent > criteria.max_change_percent:
            return False

        # Instrument type filters
        if criteria.instrument_types and instrument.instrument_type not in criteria.instrument_types:
            return False

        # Country filters
        if criteria.countries and instrument.country not in criteria.countries:
            return False

        # ETF filter
        if criteria.is_etf is not None:
            is_etf = instrument.instrument_type == InstrumentType.ETF
            if criteria.is_etf != is_etf:
                return False

        return True
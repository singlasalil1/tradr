"""
Yahoo Finance data provider implementation using yfinance.
"""

import yfinance as yf
import logging
import time
from typing import List, Dict, Any, Optional
from datetime import datetime

try:
    from ..interfaces.data_provider_interface import IDataProvider
    from ..models.instrument import (
        Instrument, MarketData, ScreenerCriteria, ScreenerResult,
        InstrumentType, MarketStatus
    )
except ImportError:
    # Fallback for absolute imports
    from interfaces.data_provider_interface import IDataProvider
    from models.instrument import (
        Instrument, MarketData, ScreenerCriteria, ScreenerResult,
        InstrumentType, MarketStatus
    )

logger = logging.getLogger(__name__)


class YFinanceProvider(IDataProvider):
    """Yahoo Finance data provider using yfinance library."""

    def __init__(self):
        """Initialize Yahoo Finance provider."""
        self.rate_limit_delay = 0.1  # 100ms between requests to be respectful

    def get_provider_name(self) -> str:
        """Get the name of the data provider."""
        return "Yahoo Finance"

    def is_available(self) -> bool:
        """Check if the data provider is available."""
        try:
            # Test with a simple ticker fetch
            ticker = yf.Ticker("AAPL")
            info = ticker.info
            return info and 'symbol' in info
        except Exception as e:
            logger.error(f"Yahoo Finance availability check failed: {e}")
            return False

    def search_instruments(self, query: str, limit: int = 20) -> List[Instrument]:
        """Search for instruments by name or symbol."""
        try:
            # Yahoo Finance doesn't have a native search API in yfinance
            # We'll implement a basic search using common symbols
            # In production, you might use a separate search service or database

            instruments = []

            # Try direct symbol lookup first
            try:
                ticker = yf.Ticker(query.upper())
                info = ticker.info
                if info and info.get('symbol'):
                    instrument = self._create_instrument_from_info(info)
                    if instrument:
                        instruments.append(instrument)
            except:
                pass

            # For demo purposes, return popular stocks that match the query
            popular_stocks = {
                'AAPL': 'Apple Inc.',
                'MSFT': 'Microsoft Corporation',
                'GOOGL': 'Alphabet Inc.',
                'AMZN': 'Amazon.com Inc.',
                'TSLA': 'Tesla, Inc.',
                'META': 'Meta Platforms, Inc.',
                'NVDA': 'NVIDIA Corporation',
                'NFLX': 'Netflix, Inc.',
                'ADBE': 'Adobe Inc.',
                'CRM': 'Salesforce, Inc.',
                'PYPL': 'PayPal Holdings, Inc.',
                'INTC': 'Intel Corporation',
                'AMD': 'Advanced Micro Devices, Inc.',
                'QCOM': 'QUALCOMM Incorporated',
                'AVGO': 'Broadcom Inc.',
                'TXN': 'Texas Instruments Incorporated',
                'ORCL': 'Oracle Corporation',
                'IBM': 'International Business Machines Corporation',
                'CSCO': 'Cisco Systems, Inc.',
                'UBER': 'Uber Technologies, Inc.'
            }

            query_lower = query.lower()
            matches = []

            for symbol, name in popular_stocks.items():
                if (query_lower in symbol.lower() or
                    query_lower in name.lower()):
                    matches.append((symbol, name))

            # Get detailed info for matches
            for symbol, name in matches[:limit]:
                if len(instruments) >= limit:
                    break

                try:
                    ticker = yf.Ticker(symbol)
                    info = ticker.info

                    if info and info.get('symbol'):
                        instrument = self._create_instrument_from_info(info)
                        if instrument and instrument not in instruments:
                            instruments.append(instrument)

                    time.sleep(self.rate_limit_delay)
                except:
                    continue

            return instruments[:limit]

        except Exception as e:
            logger.error(f"Error searching instruments: {e}")
            return []

    def get_instrument_details(self, symbol: str) -> Optional[Instrument]:
        """Get detailed information for a specific instrument."""
        try:
            ticker = yf.Ticker(symbol.upper())
            info = ticker.info

            if not info or not info.get('symbol'):
                return None

            return self._create_instrument_from_info(info)

        except Exception as e:
            logger.error(f"Error getting instrument details for {symbol}: {e}")
            return None

    def get_market_data(self, symbol: str) -> Optional[MarketData]:
        """Get current market data for an instrument."""
        try:
            ticker = yf.Ticker(symbol.upper())
            info = ticker.info

            if not info or not info.get('symbol'):
                return None

            # Get current price and other market data
            current_price = info.get('currentPrice') or info.get('regularMarketPrice')
            if not current_price:
                return None

            # Determine market status
            market_status = self._get_market_status(info)

            market_data = MarketData(
                symbol=symbol.upper(),
                price=float(current_price),
                volume=info.get('volume'),
                bid=info.get('bid'),
                ask=info.get('ask'),
                bid_size=info.get('bidSize'),
                ask_size=info.get('askSize'),
                open_price=info.get('open') or info.get('regularMarketOpen'),
                high_price=info.get('dayHigh') or info.get('regularMarketDayHigh'),
                low_price=info.get('dayLow') or info.get('regularMarketDayLow'),
                previous_close=info.get('previousClose') or info.get('regularMarketPreviousClose'),
                change=info.get('regularMarketChange'),
                change_percent=info.get('regularMarketChangePercent'),
                market_status=market_status,
                timestamp=datetime.now()
            )

            return market_data

        except Exception as e:
            logger.error(f"Error getting market data for {symbol}: {e}")
            return None

    def get_market_data_batch(self, symbols: List[str]) -> Dict[str, MarketData]:
        """Get market data for multiple instruments."""
        market_data = {}

        # Yahoo Finance allows batch requests, but we'll do individual requests
        # to be more reliable and handle errors per symbol
        for symbol in symbols:
            try:
                data = self.get_market_data(symbol)
                if data:
                    market_data[symbol] = data

                time.sleep(self.rate_limit_delay)  # Rate limiting

            except Exception as e:
                logger.error(f"Error getting market data for {symbol} in batch: {e}")
                continue

        return market_data

    def screen_stocks(self, criteria: ScreenerCriteria) -> ScreenerResult:
        """Screen stocks based on criteria."""
        start_time = time.time()

        try:
            # Yahoo Finance doesn't have a native screener in yfinance
            # We'll use a predefined list of popular stocks and filter them

            popular_symbols = [
                "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "META", "NVDA", "NFLX",
                "ADBE", "CRM", "PYPL", "INTC", "AMD", "QCOM", "AVGO", "TXN",
                "ORCL", "IBM", "CSCO", "UBER", "LYFT", "SNAP", "ZOOM", "SQ",
                "ROKU", "TWLO", "OKTA", "ZM", "DOCU", "CRWD", "NET", "DDOG",
                "SNOW", "PLTR", "COIN", "HOOD", "RBLX", "U", "DKNG", "PTON",

                # Add some ETFs
                "SPY", "QQQ", "IWM", "VTI", "VOO", "ARKK", "XLK", "XLF",
                "XLE", "XLI", "XLV", "XLP", "XLU", "XLRE", "XLY", "XLB",

                # Add some other sectors
                "JPM", "BAC", "WFC", "GS", "MS", "C", "BLK", "AXP",
                "JNJ", "PFE", "UNH", "MRK", "ABBV", "TMO", "DHR", "BMY",
                "XOM", "CVX", "COP", "EOG", "SLB", "MPC", "VLO", "PSX"
            ]

            # Limit symbols based on criteria
            symbols_to_check = popular_symbols[:min(len(popular_symbols), criteria.limit * 2)]

            # Get market data and instrument details
            instruments = []
            market_data = {}

            for symbol in symbols_to_check:
                try:
                    instrument = self.get_instrument_details(symbol)
                    data = self.get_market_data(symbol)

                    if instrument and data:
                        # Apply filtering criteria
                        if self._matches_criteria(instrument, data, criteria):
                            instruments.append(instrument)
                            market_data[symbol] = data

                        if len(instruments) >= criteria.limit:
                            break

                    time.sleep(self.rate_limit_delay)

                except Exception as e:
                    logger.error(f"Error processing {symbol} in screening: {e}")
                    continue

            execution_time = (time.time() - start_time) * 1000

            return ScreenerResult(
                instruments=instruments,
                market_data=market_data,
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
        # Yahoo Finance doesn't provide a comprehensive list endpoint
        logger.warning("get_all_instruments not fully implemented for Yahoo Finance")
        return []

    def get_supported_exchanges(self) -> List[str]:
        """Get list of supported exchanges."""
        return [
            "NASDAQ", "NYSE", "AMEX", "OTC", "TSX", "LSE", "FRA", "ETR",
            "PAR", "AMS", "BRU", "SWX", "MIL", "MCE", "ASX", "HKG",
            "NMS", "NGM", "NCM", "NYQ", "PCX", "PNK"
        ]

    def get_supported_sectors(self) -> List[str]:
        """Get list of supported sectors."""
        return [
            "Technology", "Healthcare", "Financial Services", "Consumer Cyclical",
            "Communication Services", "Industrials", "Consumer Defensive",
            "Energy", "Utilities", "Real Estate", "Basic Materials"
        ]

    def _create_instrument_from_info(self, info: Dict[str, Any]) -> Optional[Instrument]:
        """Create Instrument object from Yahoo Finance info."""
        try:
            symbol = info.get('symbol', '').upper()
            if not symbol:
                return None

            # Map Yahoo Finance quote type to our instrument type
            quote_type = info.get('quoteType', 'EQUITY')
            instrument_type = self._map_quote_type(quote_type)

            return Instrument(
                symbol=symbol,
                name=info.get('longName') or info.get('shortName', symbol),
                exchange=info.get('exchange', ''),
                instrument_type=instrument_type,
                currency=info.get('currency', 'USD'),
                country=info.get('country', 'US'),
                sector=info.get('sector'),
                industry=info.get('industry'),
                market_cap=info.get('marketCap'),
                description=info.get('longBusinessSummary'),
                website=info.get('website'),
                metadata={
                    'quote_type': quote_type,
                    'market': info.get('market'),
                    'full_exchange_name': info.get('fullExchangeName'),
                    'financial_currency': info.get('financialCurrency'),
                    'time_zone': info.get('timeZoneFullName'),
                    'uuid': info.get('uuid'),
                    'message_board_id': info.get('messageBoardId')
                }
            )

        except Exception as e:
            logger.error(f"Error creating instrument from Yahoo Finance info: {e}")
            return None

    def _map_quote_type(self, quote_type: str) -> InstrumentType:
        """Map Yahoo Finance quote type to our instrument type."""
        type_mapping = {
            "EQUITY": InstrumentType.STOCK,
            "ETF": InstrumentType.ETF,
            "MUTUALFUND": InstrumentType.MUTUAL_FUND,
            "BOND": InstrumentType.BOND,
            "OPTION": InstrumentType.OPTION,
            "FUTURE": InstrumentType.FUTURE,
            "CRYPTOCURRENCY": InstrumentType.CRYPTO,
            "INDEX": InstrumentType.ETF  # Treat indices as ETFs for simplicity
        }
        return type_mapping.get(quote_type.upper(), InstrumentType.STOCK)

    def _get_market_status(self, info: Dict[str, Any]) -> MarketStatus:
        """Determine market status from Yahoo Finance info."""
        market_state = info.get('marketState', 'CLOSED').upper()

        status_mapping = {
            'REGULAR': MarketStatus.OPEN,
            'CLOSED': MarketStatus.CLOSED,
            'PRE': MarketStatus.PRE_MARKET,
            'PREPRE': MarketStatus.PRE_MARKET,
            'POST': MarketStatus.AFTER_HOURS,
            'POSTPOST': MarketStatus.AFTER_HOURS,
            'HALTED': MarketStatus.HALTED
        }

        return status_mapping.get(market_state, MarketStatus.CLOSED)

    def _matches_criteria(self, instrument: Instrument, data: MarketData, criteria: ScreenerCriteria) -> bool:
        """Check if instrument matches screening criteria."""
        # Price filters
        if criteria.min_price is not None and data.price < criteria.min_price:
            return False
        if criteria.max_price is not None and data.price > criteria.max_price:
            return False

        # Volume filters
        if criteria.min_volume is not None and (not data.volume or data.volume < criteria.min_volume):
            return False
        if criteria.max_volume is not None and data.volume and data.volume > criteria.max_volume:
            return False

        # Market cap filters
        if criteria.min_market_cap is not None and (not instrument.market_cap or instrument.market_cap < criteria.min_market_cap):
            return False
        if criteria.max_market_cap is not None and instrument.market_cap and instrument.market_cap > criteria.max_market_cap:
            return False

        # Change filters
        if criteria.min_change_percent is not None and (not data.change_percent or data.change_percent < criteria.min_change_percent):
            return False
        if criteria.max_change_percent is not None and data.change_percent and data.change_percent > criteria.max_change_percent:
            return False

        # Sector filters
        if criteria.sectors and instrument.sector and instrument.sector not in criteria.sectors:
            return False

        # Industry filters
        if criteria.industries and instrument.industry and instrument.industry not in criteria.industries:
            return False

        # Exchange filters
        if criteria.exchanges and instrument.exchange and instrument.exchange not in criteria.exchanges:
            return False

        # Country filters
        if criteria.countries and instrument.country not in criteria.countries:
            return False

        # Instrument type filters
        if criteria.instrument_types and instrument.instrument_type not in criteria.instrument_types:
            return False

        # ETF filter
        if criteria.is_etf is not None:
            is_etf = instrument.instrument_type == InstrumentType.ETF
            if criteria.is_etf != is_etf:
                return False

        return True
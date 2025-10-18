"""
Data models for stock instruments and market data.
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum


class InstrumentType(Enum):
    """Types of financial instruments."""
    STOCK = "stock"
    ETF = "etf"
    MUTUAL_FUND = "mutual_fund"
    BOND = "bond"
    OPTION = "option"
    FUTURE = "future"
    CRYPTO = "crypto"


class MarketStatus(Enum):
    """Market trading status."""
    OPEN = "open"
    CLOSED = "closed"
    PRE_MARKET = "pre_market"
    AFTER_HOURS = "after_hours"
    HALTED = "halted"


@dataclass
class Instrument:
    """Core instrument data model."""
    symbol: str
    name: str
    exchange: str
    instrument_type: InstrumentType
    currency: str = "USD"
    country: str = "US"
    sector: Optional[str] = None
    industry: Optional[str] = None
    market_cap: Optional[float] = None
    description: Optional[str] = None
    website: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'symbol': self.symbol,
            'name': self.name,
            'exchange': self.exchange,
            'instrument_type': self.instrument_type.value,
            'currency': self.currency,
            'country': self.country,
            'sector': self.sector,
            'industry': self.industry,
            'market_cap': self.market_cap,
            'description': self.description,
            'website': self.website,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'metadata': self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Instrument':
        """Create instrument from dictionary."""
        return cls(
            symbol=data['symbol'],
            name=data['name'],
            exchange=data['exchange'],
            instrument_type=InstrumentType(data['instrument_type']),
            currency=data.get('currency', 'USD'),
            country=data.get('country', 'US'),
            sector=data.get('sector'),
            industry=data.get('industry'),
            market_cap=data.get('market_cap'),
            description=data.get('description'),
            website=data.get('website'),
            created_at=datetime.fromisoformat(data['created_at']) if isinstance(data.get('created_at'), str) else data.get('created_at', datetime.now()),
            updated_at=datetime.fromisoformat(data['updated_at']) if isinstance(data.get('updated_at'), str) else data.get('updated_at', datetime.now()),
            metadata=data.get('metadata', {})
        )


@dataclass
class MarketData:
    """Current market data for an instrument."""
    symbol: str
    price: float
    volume: Optional[int] = None
    bid: Optional[float] = None
    ask: Optional[float] = None
    bid_size: Optional[int] = None
    ask_size: Optional[int] = None
    open_price: Optional[float] = None
    high_price: Optional[float] = None
    low_price: Optional[float] = None
    previous_close: Optional[float] = None
    change: Optional[float] = None
    change_percent: Optional[float] = None
    market_status: MarketStatus = MarketStatus.CLOSED
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'symbol': self.symbol,
            'price': self.price,
            'volume': self.volume,
            'bid': self.bid,
            'ask': self.ask,
            'bid_size': self.bid_size,
            'ask_size': self.ask_size,
            'open_price': self.open_price,
            'high_price': self.high_price,
            'low_price': self.low_price,
            'previous_close': self.previous_close,
            'change': self.change,
            'change_percent': self.change_percent,
            'market_status': self.market_status.value,
            'timestamp': self.timestamp.isoformat()
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MarketData':
        """Create market data from dictionary."""
        return cls(
            symbol=data['symbol'],
            price=data['price'],
            volume=data.get('volume'),
            bid=data.get('bid'),
            ask=data.get('ask'),
            bid_size=data.get('bid_size'),
            ask_size=data.get('ask_size'),
            open_price=data.get('open_price'),
            high_price=data.get('high_price'),
            low_price=data.get('low_price'),
            previous_close=data.get('previous_close'),
            change=data.get('change'),
            change_percent=data.get('change_percent'),
            market_status=MarketStatus(data.get('market_status', MarketStatus.CLOSED.value)),
            timestamp=datetime.fromisoformat(data['timestamp']) if isinstance(data.get('timestamp'), str) else data.get('timestamp', datetime.now())
        )


@dataclass
class ScreenerCriteria:
    """Criteria for screening stocks."""
    min_market_cap: Optional[float] = None
    max_market_cap: Optional[float] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    min_volume: Optional[int] = None
    max_volume: Optional[int] = None
    sectors: Optional[List[str]] = None
    industries: Optional[List[str]] = None
    exchanges: Optional[List[str]] = None
    countries: Optional[List[str]] = None
    instrument_types: Optional[List[InstrumentType]] = None
    min_change_percent: Optional[float] = None
    max_change_percent: Optional[float] = None
    has_options: Optional[bool] = None
    is_etf: Optional[bool] = None
    exclude_otc: bool = True
    limit: int = 100

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'min_market_cap': self.min_market_cap,
            'max_market_cap': self.max_market_cap,
            'min_price': self.min_price,
            'max_price': self.max_price,
            'min_volume': self.min_volume,
            'max_volume': self.max_volume,
            'sectors': self.sectors,
            'industries': self.industries,
            'exchanges': self.exchanges,
            'countries': self.countries,
            'instrument_types': [t.value for t in self.instrument_types] if self.instrument_types else None,
            'min_change_percent': self.min_change_percent,
            'max_change_percent': self.max_change_percent,
            'has_options': self.has_options,
            'is_etf': self.is_etf,
            'exclude_otc': self.exclude_otc,
            'limit': self.limit
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ScreenerCriteria':
        """Create screener criteria from dictionary."""
        instrument_types = None
        if data.get('instrument_types'):
            instrument_types = [InstrumentType(t) for t in data['instrument_types']]

        return cls(
            min_market_cap=data.get('min_market_cap'),
            max_market_cap=data.get('max_market_cap'),
            min_price=data.get('min_price'),
            max_price=data.get('max_price'),
            min_volume=data.get('min_volume'),
            max_volume=data.get('max_volume'),
            sectors=data.get('sectors'),
            industries=data.get('industries'),
            exchanges=data.get('exchanges'),
            countries=data.get('countries'),
            instrument_types=instrument_types,
            min_change_percent=data.get('min_change_percent'),
            max_change_percent=data.get('max_change_percent'),
            has_options=data.get('has_options'),
            is_etf=data.get('is_etf'),
            exclude_otc=data.get('exclude_otc', True),
            limit=data.get('limit', 100)
        )


@dataclass
class ScreenerResult:
    """Result from stock screening."""
    instruments: List[Instrument]
    market_data: Dict[str, MarketData]
    criteria: ScreenerCriteria
    total_matches: int
    execution_time_ms: float
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            'instruments': [inst.to_dict() for inst in self.instruments],
            'market_data': {k: v.to_dict() for k, v in self.market_data.items()},
            'criteria': self.criteria.to_dict(),
            'total_matches': self.total_matches,
            'execution_time_ms': self.execution_time_ms,
            'timestamp': self.timestamp.isoformat()
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ScreenerResult':
        """Create screener result from dictionary."""
        instruments = [Instrument.from_dict(inst) for inst in data['instruments']]
        market_data = {k: MarketData.from_dict(v) for k, v in data['market_data'].items()}
        criteria = ScreenerCriteria.from_dict(data['criteria'])

        return cls(
            instruments=instruments,
            market_data=market_data,
            criteria=criteria,
            total_matches=data['total_matches'],
            execution_time_ms=data['execution_time_ms'],
            timestamp=datetime.fromisoformat(data['timestamp']) if isinstance(data.get('timestamp'), str) else data.get('timestamp', datetime.now())
        )
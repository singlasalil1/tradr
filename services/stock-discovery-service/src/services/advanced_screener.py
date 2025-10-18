"""
Advanced stock screening capabilities inspired by ScanX and similar platforms.
"""

import logging
from typing import List, Dict, Any, Optional, Set, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum

from ..models.instrument import (
    Instrument, MarketData, ScreenerCriteria, ScreenerResult,
    InstrumentType, MarketStatus
)
from ..interfaces.data_provider_interface import IDataProvider

logger = logging.getLogger(__name__)


class ComparisonOperator(Enum):
    """Operators for numeric comparisons."""
    GREATER_THAN = "gt"
    GREATER_EQUAL = "gte"
    LESS_THAN = "lt"
    LESS_EQUAL = "lte"
    EQUAL = "eq"
    NOT_EQUAL = "ne"
    BETWEEN = "between"


class TextOperator(Enum):
    """Operators for text comparisons."""
    CONTAINS = "contains"
    STARTS_WITH = "starts_with"
    ENDS_WITH = "ends_with"
    EXACT_MATCH = "exact"
    REGEX_MATCH = "regex"


@dataclass
class NumericFilter:
    """Numeric filter for screening."""
    field: str
    operator: ComparisonOperator
    value: float
    value2: Optional[float] = None  # For BETWEEN operator

    def matches(self, data: Dict[str, Any]) -> bool:
        """Check if data matches this filter."""
        field_value = data.get(self.field)
        if field_value is None:
            return False

        try:
            field_value = float(field_value)
        except (ValueError, TypeError):
            return False

        if self.operator == ComparisonOperator.GREATER_THAN:
            return field_value > self.value
        elif self.operator == ComparisonOperator.GREATER_EQUAL:
            return field_value >= self.value
        elif self.operator == ComparisonOperator.LESS_THAN:
            return field_value < self.value
        elif self.operator == ComparisonOperator.LESS_EQUAL:
            return field_value <= self.value
        elif self.operator == ComparisonOperator.EQUAL:
            return abs(field_value - self.value) < 0.0001  # Float comparison
        elif self.operator == ComparisonOperator.NOT_EQUAL:
            return abs(field_value - self.value) >= 0.0001
        elif self.operator == ComparisonOperator.BETWEEN:
            if self.value2 is None:
                return False
            min_val, max_val = min(self.value, self.value2), max(self.value, self.value2)
            return min_val <= field_value <= max_val

        return False


@dataclass
class TextFilter:
    """Text filter for screening."""
    field: str
    operator: TextOperator
    value: str
    case_sensitive: bool = False

    def matches(self, data: Dict[str, Any]) -> bool:
        """Check if data matches this filter."""
        field_value = data.get(self.field)
        if field_value is None:
            return False

        field_value = str(field_value)
        search_value = self.value

        if not self.case_sensitive:
            field_value = field_value.lower()
            search_value = search_value.lower()

        if self.operator == TextOperator.CONTAINS:
            return search_value in field_value
        elif self.operator == TextOperator.STARTS_WITH:
            return field_value.startswith(search_value)
        elif self.operator == TextOperator.ENDS_WITH:
            return field_value.endswith(search_value)
        elif self.operator == TextOperator.EXACT_MATCH:
            return field_value == search_value
        elif self.operator == TextOperator.REGEX_MATCH:
            import re
            try:
                pattern = re.compile(self.value, re.IGNORECASE if not self.case_sensitive else 0)
                return bool(pattern.search(field_value))
            except re.error:
                return False

        return False


@dataclass
class ListFilter:
    """Filter for fields that should match one of several values."""
    field: str
    values: List[str]
    include: bool = True  # True for whitelist, False for blacklist

    def matches(self, data: Dict[str, Any]) -> bool:
        """Check if data matches this filter."""
        field_value = data.get(self.field)
        if field_value is None:
            return not self.include  # If field is None, include only for blacklist

        field_value = str(field_value)
        is_in_list = field_value in self.values

        return is_in_list if self.include else not is_in_list


@dataclass
class AdvancedScreenerCriteria:
    """Advanced screening criteria with flexible filters."""
    numeric_filters: List[NumericFilter]
    text_filters: List[TextFilter]
    list_filters: List[ListFilter]
    limit: int = 100
    sort_by: Optional[str] = None
    sort_desc: bool = True
    include_etfs: bool = True
    include_stocks: bool = True
    min_market_cap: Optional[float] = None
    exclude_penny_stocks: bool = True  # Exclude stocks under $5
    exclude_otc: bool = True

    def to_basic_criteria(self) -> ScreenerCriteria:
        """Convert to basic ScreenerCriteria for compatibility."""
        instrument_types = []
        if self.include_stocks:
            instrument_types.append(InstrumentType.STOCK)
        if self.include_etfs:
            instrument_types.append(InstrumentType.ETF)

        return ScreenerCriteria(
            min_market_cap=self.min_market_cap,
            min_price=5.0 if self.exclude_penny_stocks else None,
            exclude_otc=self.exclude_otc,
            instrument_types=instrument_types,
            limit=self.limit
        )


class AdvancedScreener:
    """Advanced stock screener with flexible filtering capabilities."""

    def __init__(self, data_provider: IDataProvider):
        """
        Initialize advanced screener.

        Args:
            data_provider: Data provider to use for screening
        """
        self.data_provider = data_provider
        self.custom_filters: Dict[str, Callable[[Dict[str, Any]], bool]] = {}

    def add_custom_filter(self, name: str, filter_func: Callable[[Dict[str, Any]], bool]) -> None:
        """
        Add a custom filter function.

        Args:
            name: Filter name
            filter_func: Function that takes data dict and returns bool
        """
        self.custom_filters[name] = filter_func

    def screen_with_advanced_criteria(self, criteria: AdvancedScreenerCriteria) -> ScreenerResult:
        """
        Screen stocks with advanced criteria.

        Args:
            criteria: Advanced screening criteria

        Returns:
            Screening results
        """
        start_time = datetime.now()

        try:
            # Start with basic screening using the data provider
            basic_criteria = criteria.to_basic_criteria()
            basic_result = self.data_provider.screen_stocks(basic_criteria)

            # Apply advanced filters
            filtered_instruments = []
            filtered_market_data = {}

            for instrument in basic_result.instruments:
                symbol = instrument.symbol
                market_data = basic_result.market_data.get(symbol)

                # Combine instrument and market data for filtering
                combined_data = self._combine_data(instrument, market_data)

                # Apply all filters
                if self._apply_all_filters(combined_data, criteria):
                    filtered_instruments.append(instrument)
                    if market_data:
                        filtered_market_data[symbol] = market_data

            # Sort results if requested
            if criteria.sort_by:
                filtered_instruments = self._sort_results(
                    filtered_instruments,
                    filtered_market_data,
                    criteria.sort_by,
                    criteria.sort_desc
                )

            # Limit results
            filtered_instruments = filtered_instruments[:criteria.limit]
            filtered_market_data = {
                symbol: data for symbol, data in filtered_market_data.items()
                if any(inst.symbol == symbol for inst in filtered_instruments)
            }

            execution_time = (datetime.now() - start_time).total_seconds() * 1000

            return ScreenerResult(
                instruments=filtered_instruments,
                market_data=filtered_market_data,
                criteria=basic_criteria,  # Use basic criteria for compatibility
                total_matches=len(filtered_instruments),
                execution_time_ms=execution_time
            )

        except Exception as e:
            logger.error(f"Error in advanced screening: {e}")
            execution_time = (datetime.now() - start_time).total_seconds() * 1000

            return ScreenerResult(
                instruments=[],
                market_data={},
                criteria=basic_criteria,
                total_matches=0,
                execution_time_ms=execution_time
            )

    def create_momentum_screen(
        self,
        min_change_percent: float = 5.0,
        min_volume: int = 1000000,
        min_price: float = 5.0,
        limit: int = 50
    ) -> AdvancedScreenerCriteria:
        """
        Create criteria for momentum screening (like ScanX momentum scanner).

        Args:
            min_change_percent: Minimum price change percentage
            min_volume: Minimum volume
            min_price: Minimum stock price
            limit: Maximum results

        Returns:
            Advanced screening criteria
        """
        return AdvancedScreenerCriteria(
            numeric_filters=[
                NumericFilter("change_percent", ComparisonOperator.GREATER_EQUAL, min_change_percent),
                NumericFilter("volume", ComparisonOperator.GREATER_EQUAL, min_volume),
                NumericFilter("price", ComparisonOperator.GREATER_EQUAL, min_price)
            ],
            text_filters=[],
            list_filters=[],
            limit=limit,
            sort_by="change_percent",
            sort_desc=True,
            exclude_penny_stocks=True,
            exclude_otc=True
        )

    def create_volume_surge_screen(
        self,
        min_volume_ratio: float = 2.0,  # Volume vs average
        min_volume: int = 500000,
        limit: int = 50
    ) -> AdvancedScreenerCriteria:
        """
        Create criteria for volume surge screening.

        Args:
            min_volume_ratio: Minimum volume ratio vs average
            min_volume: Minimum absolute volume
            limit: Maximum results

        Returns:
            Advanced screening criteria
        """
        return AdvancedScreenerCriteria(
            numeric_filters=[
                NumericFilter("volume", ComparisonOperator.GREATER_EQUAL, min_volume),
                # Note: volume_ratio would need to be calculated by provider
                NumericFilter("volume_ratio", ComparisonOperator.GREATER_EQUAL, min_volume_ratio)
            ],
            text_filters=[],
            list_filters=[],
            limit=limit,
            sort_by="volume",
            sort_desc=True,
            exclude_penny_stocks=True,
            exclude_otc=True
        )

    def create_price_range_screen(
        self,
        min_price: float,
        max_price: float,
        sectors: Optional[List[str]] = None,
        limit: int = 100
    ) -> AdvancedScreenerCriteria:
        """
        Create criteria for price range screening.

        Args:
            min_price: Minimum stock price
            max_price: Maximum stock price
            sectors: Specific sectors to include
            limit: Maximum results

        Returns:
            Advanced screening criteria
        """
        numeric_filters = [
            NumericFilter("price", ComparisonOperator.BETWEEN, min_price, max_price)
        ]

        list_filters = []
        if sectors:
            list_filters.append(ListFilter("sector", sectors, include=True))

        return AdvancedScreenerCriteria(
            numeric_filters=numeric_filters,
            text_filters=[],
            list_filters=list_filters,
            limit=limit,
            sort_by="market_cap",
            sort_desc=True,
            exclude_otc=True
        )

    def create_market_cap_screen(
        self,
        cap_category: str,  # "large", "mid", "small", "micro"
        min_volume: int = 100000,
        limit: int = 100
    ) -> AdvancedScreenerCriteria:
        """
        Create criteria for market cap based screening.

        Args:
            cap_category: Market cap category
            min_volume: Minimum volume
            limit: Maximum results

        Returns:
            Advanced screening criteria
        """
        # Market cap ranges (in billions)
        cap_ranges = {
            "large": (10.0, None),      # $10B+
            "mid": (2.0, 10.0),         # $2B - $10B
            "small": (0.3, 2.0),        # $300M - $2B
            "micro": (0.05, 0.3)        # $50M - $300M
        }

        min_cap, max_cap = cap_ranges.get(cap_category, (None, None))
        if min_cap is None:
            raise ValueError(f"Unknown market cap category: {cap_category}")

        numeric_filters = [
            NumericFilter("volume", ComparisonOperator.GREATER_EQUAL, min_volume)
        ]

        if min_cap:
            numeric_filters.append(
                NumericFilter("market_cap", ComparisonOperator.GREATER_EQUAL, min_cap * 1e9)
            )
        if max_cap:
            numeric_filters.append(
                NumericFilter("market_cap", ComparisonOperator.LESS_THAN, max_cap * 1e9)
            )

        return AdvancedScreenerCriteria(
            numeric_filters=numeric_filters,
            text_filters=[],
            list_filters=[],
            limit=limit,
            sort_by="market_cap",
            sort_desc=True,
            exclude_penny_stocks=True,
            exclude_otc=True
        )

    def create_sector_rotation_screen(
        self,
        hot_sectors: List[str],
        min_change_percent: float = 1.0,
        limit: int = 50
    ) -> AdvancedScreenerCriteria:
        """
        Create criteria for sector rotation screening.

        Args:
            hot_sectors: Sectors showing strength
            min_change_percent: Minimum price change
            limit: Maximum results

        Returns:
            Advanced screening criteria
        """
        return AdvancedScreenerCriteria(
            numeric_filters=[
                NumericFilter("change_percent", ComparisonOperator.GREATER_EQUAL, min_change_percent)
            ],
            text_filters=[],
            list_filters=[
                ListFilter("sector", hot_sectors, include=True)
            ],
            limit=limit,
            sort_by="change_percent",
            sort_desc=True,
            exclude_penny_stocks=True,
            exclude_otc=True
        )

    def _combine_data(self, instrument: Instrument, market_data: Optional[MarketData]) -> Dict[str, Any]:
        """Combine instrument and market data into a single dict for filtering."""
        combined = instrument.to_dict()

        if market_data:
            market_dict = market_data.to_dict()
            combined.update(market_dict)

        return combined

    def _apply_all_filters(self, data: Dict[str, Any], criteria: AdvancedScreenerCriteria) -> bool:
        """Apply all filters to the data."""
        # Apply numeric filters
        for filter_obj in criteria.numeric_filters:
            if not filter_obj.matches(data):
                return False

        # Apply text filters
        for filter_obj in criteria.text_filters:
            if not filter_obj.matches(data):
                return False

        # Apply list filters
        for filter_obj in criteria.list_filters:
            if not filter_obj.matches(data):
                return False

        # Apply custom filters
        for filter_name, filter_func in self.custom_filters.items():
            try:
                if not filter_func(data):
                    return False
            except Exception as e:
                logger.error(f"Error in custom filter {filter_name}: {e}")
                return False

        return True

    def _sort_results(
        self,
        instruments: List[Instrument],
        market_data: Dict[str, MarketData],
        sort_by: str,
        desc: bool
    ) -> List[Instrument]:
        """Sort results by specified field."""
        def get_sort_value(instrument: Instrument) -> float:
            # Try to get value from instrument first
            if hasattr(instrument, sort_by):
                value = getattr(instrument, sort_by)
                if value is not None:
                    return float(value) if isinstance(value, (int, float)) else 0.0

            # Try to get value from market data
            symbol_data = market_data.get(instrument.symbol)
            if symbol_data and hasattr(symbol_data, sort_by):
                value = getattr(symbol_data, sort_by)
                if value is not None:
                    return float(value) if isinstance(value, (int, float)) else 0.0

            # Default fallback
            return 0.0

        try:
            return sorted(
                instruments,
                key=get_sort_value,
                reverse=desc
            )
        except Exception as e:
            logger.error(f"Error sorting results by {sort_by}: {e}")
            return instruments
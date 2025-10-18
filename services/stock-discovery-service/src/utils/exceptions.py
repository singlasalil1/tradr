"""
Custom exceptions for the stock discovery service.
"""

from typing import Optional, Dict, Any


class StockDiscoveryError(Exception):
    """Base exception for stock discovery service."""

    def __init__(
        self,
        message: str,
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code or self.__class__.__name__.upper()
        self.details = details or {}

    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary representation."""
        return {
            "error": self.__class__.__name__,
            "message": self.message,
            "error_code": self.error_code,
            "details": self.details
        }


class ConfigurationError(StockDiscoveryError):
    """Raised when there's a configuration error."""
    pass


class DataProviderError(StockDiscoveryError):
    """Base exception for data provider errors."""
    pass


class ProviderNotFoundError(DataProviderError):
    """Raised when a requested data provider is not found."""

    def __init__(self, provider_name: str):
        super().__init__(
            f"Data provider '{provider_name}' not found",
            "PROVIDER_NOT_FOUND",
            {"provider": provider_name}
        )
        self.provider_name = provider_name


class ProviderNotAvailableError(DataProviderError):
    """Raised when a data provider is not available."""

    def __init__(self, provider_name: str, reason: Optional[str] = None):
        message = f"Data provider '{provider_name}' is not available"
        if reason:
            message += f": {reason}"

        super().__init__(
            message,
            "PROVIDER_NOT_AVAILABLE",
            {"provider": provider_name, "reason": reason}
        )
        self.provider_name = provider_name
        self.reason = reason


class APIRateLimitError(DataProviderError):
    """Raised when API rate limit is exceeded."""

    def __init__(
        self,
        provider_name: str,
        retry_after: Optional[int] = None,
        limit_type: str = "requests"
    ):
        message = f"Rate limit exceeded for provider '{provider_name}'"
        if retry_after:
            message += f". Retry after {retry_after} seconds"

        super().__init__(
            message,
            "RATE_LIMIT_EXCEEDED",
            {
                "provider": provider_name,
                "retry_after": retry_after,
                "limit_type": limit_type
            }
        )
        self.provider_name = provider_name
        self.retry_after = retry_after
        self.limit_type = limit_type


class APIQuotaExceededError(DataProviderError):
    """Raised when API quota is exceeded."""

    def __init__(self, provider_name: str, quota_type: str = "daily"):
        super().__init__(
            f"API quota ({quota_type}) exceeded for provider '{provider_name}'",
            "QUOTA_EXCEEDED",
            {"provider": provider_name, "quota_type": quota_type}
        )
        self.provider_name = provider_name
        self.quota_type = quota_type


class InvalidAPIKeyError(DataProviderError):
    """Raised when API key is invalid or missing."""

    def __init__(self, provider_name: str):
        super().__init__(
            f"Invalid or missing API key for provider '{provider_name}'",
            "INVALID_API_KEY",
            {"provider": provider_name}
        )
        self.provider_name = provider_name


class APITimeoutError(DataProviderError):
    """Raised when API request times out."""

    def __init__(self, provider_name: str, timeout_seconds: int):
        super().__init__(
            f"Request to provider '{provider_name}' timed out after {timeout_seconds} seconds",
            "API_TIMEOUT",
            {"provider": provider_name, "timeout": timeout_seconds}
        )
        self.provider_name = provider_name
        self.timeout_seconds = timeout_seconds


class ValidationError(StockDiscoveryError):
    """Raised when input validation fails."""

    def __init__(self, field: str, value: Any, reason: str):
        super().__init__(
            f"Validation failed for field '{field}': {reason}",
            "VALIDATION_ERROR",
            {"field": field, "value": str(value), "reason": reason}
        )
        self.field = field
        self.value = value
        self.reason = reason


class InstrumentNotFoundError(StockDiscoveryError):
    """Raised when a requested instrument is not found."""

    def __init__(self, symbol: str, provider: Optional[str] = None):
        message = f"Instrument '{symbol}' not found"
        if provider:
            message += f" in provider '{provider}'"

        super().__init__(
            message,
            "INSTRUMENT_NOT_FOUND",
            {"symbol": symbol, "provider": provider}
        )
        self.symbol = symbol
        self.provider = provider


class MarketDataNotFoundError(StockDiscoveryError):
    """Raised when market data for an instrument is not found."""

    def __init__(self, symbol: str, provider: Optional[str] = None):
        message = f"Market data for '{symbol}' not found"
        if provider:
            message += f" in provider '{provider}'"

        super().__init__(
            message,
            "MARKET_DATA_NOT_FOUND",
            {"symbol": symbol, "provider": provider}
        )
        self.symbol = symbol
        self.provider = provider


class ScreeningError(StockDiscoveryError):
    """Raised when stock screening fails."""

    def __init__(self, reason: str, criteria: Optional[Dict[str, Any]] = None):
        super().__init__(
            f"Stock screening failed: {reason}",
            "SCREENING_ERROR",
            {"reason": reason, "criteria": criteria}
        )
        self.reason = reason
        self.criteria = criteria


class CacheError(StockDiscoveryError):
    """Base exception for cache-related errors."""
    pass


class CacheConnectionError(CacheError):
    """Raised when cache connection fails."""

    def __init__(self, cache_type: str, reason: str):
        super().__init__(
            f"Failed to connect to {cache_type} cache: {reason}",
            "CACHE_CONNECTION_ERROR",
            {"cache_type": cache_type, "reason": reason}
        )
        self.cache_type = cache_type
        self.reason = reason


class ServiceUnavailableError(StockDiscoveryError):
    """Raised when the service is temporarily unavailable."""

    def __init__(self, reason: str, retry_after: Optional[int] = None):
        message = f"Service temporarily unavailable: {reason}"
        if retry_after:
            message += f". Retry after {retry_after} seconds"

        super().__init__(
            message,
            "SERVICE_UNAVAILABLE",
            {"reason": reason, "retry_after": retry_after}
        )
        self.reason = reason
        self.retry_after = retry_after


class TooManyRequestsError(StockDiscoveryError):
    """Raised when too many requests are made."""

    def __init__(self, limit: int, window: str, retry_after: Optional[int] = None):
        message = f"Too many requests: {limit} requests per {window}"
        if retry_after:
            message += f". Retry after {retry_after} seconds"

        super().__init__(
            message,
            "TOO_MANY_REQUESTS",
            {"limit": limit, "window": window, "retry_after": retry_after}
        )
        self.limit = limit
        self.window = window
        self.retry_after = retry_after


class InternalServiceError(StockDiscoveryError):
    """Raised when an internal service error occurs."""

    def __init__(self, service: str, operation: str, reason: str):
        super().__init__(
            f"Internal error in {service} during {operation}: {reason}",
            "INTERNAL_SERVICE_ERROR",
            {"service": service, "operation": operation, "reason": reason}
        )
        self.service = service
        self.operation = operation
        self.reason = reason


class InvalidFilterError(ValidationError):
    """Raised when a filter criteria is invalid."""

    def __init__(self, filter_name: str, filter_value: Any, reason: str):
        super().__init__(
            filter_name,
            filter_value,
            f"Invalid filter '{filter_name}': {reason}"
        )
        self.filter_name = filter_name


class UnsupportedOperationError(StockDiscoveryError):
    """Raised when an operation is not supported."""

    def __init__(self, operation: str, provider: Optional[str] = None):
        message = f"Operation '{operation}' is not supported"
        if provider:
            message += f" by provider '{provider}'"

        super().__init__(
            message,
            "UNSUPPORTED_OPERATION",
            {"operation": operation, "provider": provider}
        )
        self.operation = operation
        self.provider = provider


# Exception mapping for HTTP status codes
HTTP_STATUS_CODES = {
    ValidationError: 400,
    InvalidFilterError: 400,
    InstrumentNotFoundError: 404,
    MarketDataNotFoundError: 404,
    ProviderNotFoundError: 404,
    InvalidAPIKeyError: 401,
    APIQuotaExceededError: 429,
    APIRateLimitError: 429,
    TooManyRequestsError: 429,
    ProviderNotAvailableError: 503,
    ServiceUnavailableError: 503,
    APITimeoutError: 504,
    UnsupportedOperationError: 501,
    ConfigurationError: 500,
    InternalServiceError: 500,
    CacheConnectionError: 500,
    ScreeningError: 500,
    DataProviderError: 500,
    StockDiscoveryError: 500
}


def get_http_status_code(exception: Exception) -> int:
    """Get HTTP status code for an exception."""
    for exc_type, status_code in HTTP_STATUS_CODES.items():
        if isinstance(exception, exc_type):
            return status_code
    return 500  # Default to internal server error
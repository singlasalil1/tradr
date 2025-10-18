"""
Base news source implementation providing common functionality.
"""

import logging
from abc import ABC
from typing import List, Dict, Any, Optional
from datetime import datetime

from ..interfaces.news_source_interface import INewsSource
from ..interfaces.base_types import NewsArticle
from ..interfaces.config_interface import IConfigurable

logger = logging.getLogger(__name__)


class BaseNewsSource(INewsSource, IConfigurable):
    """
    Abstract base class for news sources with common functionality.
    Implements INewsSource and IConfigurable interfaces.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize base news source.
        
        Args:
            config: Configuration dictionary
        """
        self._config = config or {}
        self._is_configured = False
        self._rate_limit_info = {
            'requests_per_minute': 60,
            'requests_per_hour': 3600,
            'requests_per_day': 86400
        }

        # Initialize default configuration values
        self._timeout = 30.0
        self._max_retries = 3
        self._user_agent = self._get_default_user_agent()

        # Configure if config provided
        if self._config:
            self.configure(self._config)
        else:
            # Apply default configuration even if no config provided
            self._apply_configuration()
    
    # INewsSource implementation
    def get_supported_parameters(self) -> List[str]:
        """Get list of supported parameters for fetch_news method."""
        return ['limit', 'hours_back', 'language']
    
    def validate_symbol(self, symbol: str) -> bool:
        """Validate if symbol is supported by this source."""
        if not symbol or not symbol.strip():
            return False
        
        # Basic validation - can be overridden by subclasses
        return len(symbol) <= 10 and symbol.isalnum()
    
    def get_rate_limit(self) -> Dict[str, Any]:
        """Get rate limiting information."""
        return self._rate_limit_info.copy()
    
    # IConfigurable implementation  
    def configure(self, config: Dict[str, Any]) -> None:
        """Configure the news source."""
        try:
            self._config.update(config)
            self._apply_configuration()
            self._is_configured = True
            logger.info(f"Configured {self.get_source_name()} news source")
        except Exception as e:
            logger.error(f"Failed to configure {self.get_source_name()}: {e}")
            raise
    
    def get_configuration(self) -> Dict[str, Any]:
        """Get current configuration."""
        return self._config.copy()
    
    def validate_configuration(self, config: Dict[str, Any]) -> List[str]:
        """Validate configuration and return list of issues."""
        issues = []
        
        # Common validation logic
        if 'timeout' in config and config['timeout'] <= 0:
            issues.append("Timeout must be positive")
        
        if 'max_retries' in config and config['max_retries'] < 0:
            issues.append("Max retries cannot be negative")
        
        # Let subclasses add their validation
        issues.extend(self._validate_source_specific_config(config))
        
        return issues
    
    def get_configuration_schema(self) -> Dict[str, Any]:
        """Get JSON schema for configuration validation."""
        base_schema = {
            'type': 'object',
            'properties': {
                'timeout': {
                    'type': 'number',
                    'minimum': 0.1,
                    'maximum': 300,
                    'description': 'Request timeout in seconds'
                },
                'max_retries': {
                    'type': 'integer',
                    'minimum': 0,
                    'maximum': 5,
                    'description': 'Maximum number of retry attempts'
                },
                'user_agent': {
                    'type': 'string',
                    'description': 'Custom user agent string'
                }
            }
        }
        
        # Merge with source-specific schema
        source_schema = self._get_source_specific_schema()
        if source_schema and 'properties' in source_schema:
            base_schema['properties'].update(source_schema['properties'])
        
        return base_schema
    
    # Protected methods for subclasses
    def _apply_configuration(self) -> None:
        """Apply configuration settings. Override in subclasses."""
        # Set common configuration
        self._timeout = self._config.get('timeout', 30.0)
        self._max_retries = self._config.get('max_retries', 3)
        self._user_agent = self._config.get('user_agent', self._get_default_user_agent())
        
        # Update rate limits if provided
        if 'rate_limits' in self._config:
            self._rate_limit_info.update(self._config['rate_limits'])
    
    def _validate_source_specific_config(self, config: Dict[str, Any]) -> List[str]:
        """Validate source-specific configuration. Override in subclasses."""
        return []
    
    def _get_source_specific_schema(self) -> Optional[Dict[str, Any]]:
        """Get source-specific configuration schema. Override in subclasses."""
        return None
    
    def _get_default_user_agent(self) -> str:
        """Get default user agent string."""
        return f"HFT-News-Analyzer/1.0 ({self.get_source_name()})"
    
    def _create_article(
        self, 
        title: str, 
        content: str, 
        url: str, 
        published_date: datetime,
        metadata: Optional[Dict[str, Any]] = None
    ) -> NewsArticle:
        """
        Helper method to create NewsArticle objects with validation.
        
        Args:
            title: Article title
            content: Article content
            url: Article URL
            published_date: Publication date
            metadata: Optional metadata
            
        Returns:
            NewsArticle object
            
        Raises:
            ValueError: If article data is invalid
        """
        try:
            article = NewsArticle(
                title=title.strip(),
                content=content.strip(),
                url=url.strip(),
                published_date=published_date,
                source=self.get_source_name(),
                metadata=metadata or {}
            )
            
            # Additional validation
            if article.get_age_hours() < 0:
                logger.warning(f"Article has future date: {title[:50]}...")
            
            return article
            
        except Exception as e:
            logger.error(f"Failed to create article '{title[:50]}...': {e}")
            raise ValueError(f"Invalid article data: {e}")
    
    def _handle_fetch_error(self, error: Exception, symbol: str) -> List[NewsArticle]:
        """
        Handle errors during news fetching with logging and fallback.
        
        Args:
            error: Exception that occurred
            symbol: Symbol being fetched
            
        Returns:
            Empty list (can be overridden for fallback behavior)
        """
        logger.error(f"Error fetching news for {symbol} from {self.get_source_name()}: {error}")
        return []
    
    def _should_retry(self, attempt: int, error: Exception) -> bool:
        """
        Determine if request should be retried.
        
        Args:
            attempt: Current attempt number (0-based)
            error: Exception that occurred
            
        Returns:
            True if should retry
        """
        if attempt >= self._max_retries:
            return False
        
        # Retry on network/timeout errors, but not on authentication errors
        error_str = str(error).lower()
        retry_indicators = ['timeout', 'connection', 'network', '5xx', 'server error']
        no_retry_indicators = ['401', 'forbidden', 'unauthorized', 'api key']
        
        if any(indicator in error_str for indicator in no_retry_indicators):
            return False
        
        return any(indicator in error_str for indicator in retry_indicators)
    
    def _log_fetch_stats(
        self, 
        symbol: str, 
        articles_count: int, 
        processing_time_ms: float
    ) -> None:
        """Log statistics about news fetching."""
        logger.info(
            f"Fetched {articles_count} articles for {symbol} "
            f"from {self.get_source_name()} in {processing_time_ms:.1f}ms"
        )
    
    def __str__(self) -> str:
        """String representation of news source."""
        return f"{self.get_source_name()}(configured={self._is_configured})"
    
    def __repr__(self) -> str:
        """Detailed string representation."""
        return (
            f"{self.__class__.__name__}("
            f"source_name='{self.get_source_name()}', "
            f"configured={self._is_configured}, "
            f"available={self.is_available()})"
        )
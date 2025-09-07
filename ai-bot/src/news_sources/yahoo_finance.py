"""
Yahoo Finance news source implementation.
"""

import logging
import time
from typing import List, Dict, Any, Optional
from datetime import datetime

try:
    import yfinance as yf
    YFINANCE_AVAILABLE = True
except ImportError:
    YFINANCE_AVAILABLE = False

from .base import BaseNewsSource
from ..interfaces.base_types import NewsArticle

logger = logging.getLogger(__name__)


class YahooFinanceSource(BaseNewsSource):
    """
    Yahoo Finance news source implementation.
    Fetches news using the yfinance library.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize Yahoo Finance news source."""
        super().__init__(config)
        
        if not YFINANCE_AVAILABLE:
            logger.warning("yfinance library not available. Install with: pip install yfinance")
        
        # Yahoo-specific rate limits (conservative estimates)
        self._rate_limit_info = {
            'requests_per_minute': 30,
            'requests_per_hour': 1800,
            'requests_per_day': 43200,
            'concurrent_requests': 5
        }
    
    def get_source_name(self) -> str:
        """Return the name of this news source."""
        return "yahoo_finance"
    
    def is_available(self) -> bool:
        """Check if Yahoo Finance is currently available."""
        if not YFINANCE_AVAILABLE:
            return False
        
        try:
            # Quick test to see if we can access Yahoo Finance
            test_ticker = yf.Ticker("AAPL")
            # Just getting the ticker object doesn't make a request
            return True
        except Exception as e:
            logger.error(f"Yahoo Finance availability check failed: {e}")
            return False
    
    def fetch_news(
        self, 
        symbol: str, 
        limit: int = 20,
        **kwargs
    ) -> List[NewsArticle]:
        """
        Fetch news articles from Yahoo Finance.
        
        Args:
            symbol: Stock ticker symbol
            limit: Maximum number of articles to return
            **kwargs: Additional parameters (ignored)
            
        Returns:
            List of NewsArticle objects
        """
        if not YFINANCE_AVAILABLE:
            logger.error("yfinance library not available")
            return []
        
        if not self.validate_symbol(symbol):
            logger.error(f"Invalid symbol: {symbol}")
            return []
        
        start_time = time.time()
        articles = []
        
        try:
            logger.debug(f"Fetching Yahoo Finance news for {symbol}")
            
            # Create ticker object
            ticker = yf.Ticker(symbol)
            
            # Fetch news with retry logic
            news_data = self._fetch_with_retry(ticker, limit)
            
            # Process news items
            for item in news_data[:limit]:
                try:
                    article = self._process_news_item(item)
                    if article:
                        articles.append(article)
                except Exception as e:
                    logger.warning(f"Failed to process news item: {e}")
                    continue
            
            processing_time_ms = (time.time() - start_time) * 1000
            self._log_fetch_stats(symbol, len(articles), processing_time_ms)
            
            return articles
            
        except Exception as e:
            return self._handle_fetch_error(e, symbol)
    
    def _fetch_with_retry(self, ticker, limit: int) -> List[Dict[str, Any]]:
        """Fetch news with retry logic."""
        last_exception = None
        
        for attempt in range(self._max_retries + 1):
            try:
                news_data = ticker.news
                if news_data:
                    return news_data
                else:
                    logger.warning("No news data returned from Yahoo Finance")
                    return []
                    
            except Exception as e:
                last_exception = e
                
                if not self._should_retry(attempt, e):
                    break
                
                # Exponential backoff
                wait_time = (2 ** attempt) * 0.5
                logger.debug(f"Retrying Yahoo Finance request in {wait_time:.1f}s (attempt {attempt + 1})")
                time.sleep(wait_time)
        
        raise last_exception or Exception("All retry attempts failed")
    
    def _process_news_item(self, item: Dict[str, Any]) -> Optional[NewsArticle]:
        """
        Process a single news item from Yahoo Finance.
        
        Args:
            item: Raw news item dictionary
            
        Returns:
            NewsArticle object or None if processing fails
        """
        try:
            title = item.get('title', '').strip()
            if not title:
                logger.debug("Skipping news item without title")
                return None
            
            # Get content (summary is usually available)
            content = item.get('summary', '').strip()
            if not content:
                content = title  # Use title as content if no summary
            
            # Get URL
            url = item.get('link', '').strip()
            if not url:
                logger.debug(f"Skipping news item without URL: {title[:50]}")
                return None
            
            # Parse publication date
            published_timestamp = item.get('providerPublishTime')
            if published_timestamp:
                published_date = datetime.fromtimestamp(published_timestamp)
            else:
                logger.warning(f"No publish time for article: {title[:50]}")
                published_date = datetime.now()
            
            # Extract metadata
            metadata = {
                'publisher': item.get('publisher', ''),
                'type': item.get('type', ''),
                'uuid': item.get('uuid', ''),
                'related_tickers': item.get('relatedTickers', [])
            }
            
            return self._create_article(
                title=title,
                content=content,
                url=url,
                published_date=published_date,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error processing Yahoo Finance news item: {e}")
            return None
    
    def validate_symbol(self, symbol: str) -> bool:
        """Validate if symbol format is acceptable for Yahoo Finance."""
        if not super().validate_symbol(symbol):
            return False
        
        # Yahoo Finance specific validation
        symbol = symbol.upper().strip()
        
        # Basic format checks
        if len(symbol) > 12:  # Yahoo supports some longer symbols
            return False
        
        # Allow alphanumeric and some special characters used by Yahoo
        allowed_chars = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-')
        return all(c in allowed_chars for c in symbol)
    
    def _validate_source_specific_config(self, config: Dict[str, Any]) -> List[str]:
        """Validate Yahoo Finance specific configuration."""
        issues = []
        
        # No specific API key validation needed for Yahoo Finance
        # It's free but has rate limits
        
        return issues
    
    def _get_source_specific_schema(self) -> Optional[Dict[str, Any]]:
        """Get Yahoo Finance specific configuration schema."""
        return {
            'properties': {
                'use_cache': {
                    'type': 'boolean',
                    'description': 'Whether to cache ticker objects',
                    'default': True
                },
                'cache_ttl_minutes': {
                    'type': 'integer', 
                    'minimum': 1,
                    'maximum': 60,
                    'description': 'Cache TTL in minutes',
                    'default': 5
                }
            }
        }
    
    def get_supported_parameters(self) -> List[str]:
        """Get list of supported parameters."""
        return super().get_supported_parameters() + ['use_cache']
    
    def __str__(self) -> str:
        """String representation."""
        status = "available" if self.is_available() else "unavailable"
        return f"YahooFinanceSource({status})"
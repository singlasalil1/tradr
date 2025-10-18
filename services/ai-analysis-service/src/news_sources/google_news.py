"""
Google News RSS feed source implementation.
"""

import logging
import time
import requests
from typing import List, Dict, Any, Optional
from datetime import datetime
from urllib.parse import quote_plus

try:
    import feedparser
    FEEDPARSER_AVAILABLE = True
except ImportError:
    FEEDPARSER_AVAILABLE = False

from .base import BaseNewsSource
from ..interfaces.base_types import NewsArticle

logger = logging.getLogger(__name__)


class GoogleNewsSource(BaseNewsSource):
    """
    Google News RSS feed source implementation.
    Fetches news using Google News RSS feeds.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize Google News source."""
        super().__init__(config)
        
        if not FEEDPARSER_AVAILABLE:
            logger.warning("feedparser library not available. Install with: pip install feedparser")
        
        self._base_url = "https://news.google.com/rss/search"
        
        # Google News rate limits (conservative estimates)
        self._rate_limit_info = {
            'requests_per_minute': 60,
            'requests_per_hour': 3600,
            'requests_per_day': 86400,
            'concurrent_requests': 10
        }
    
    def get_source_name(self) -> str:
        """Return the name of this news source."""
        return "google_news"
    
    def is_available(self) -> bool:
        """Check if Google News is currently available."""
        if not FEEDPARSER_AVAILABLE:
            return False
        
        try:
            # Quick test to see if we can access Google News
            test_url = f"{self._base_url}?q=test&hl=en-US&gl=US&ceid=US:en"
            response = requests.head(test_url, timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Google News availability check failed: {e}")
            return False
    
    def fetch_news(
        self, 
        symbol: str, 
        limit: int = 20,
        query: Optional[str] = None,
        language: str = "en-US",
        country: str = "US",
        **kwargs
    ) -> List[NewsArticle]:
        """
        Fetch news articles from Google News RSS.
        
        Args:
            symbol: Stock ticker symbol
            limit: Maximum number of articles to return
            query: Custom search query (defaults to symbol)
            language: Language code (e.g., 'en-US')
            country: Country code (e.g., 'US')
            **kwargs: Additional parameters
            
        Returns:
            List of NewsArticle objects
        """
        if not FEEDPARSER_AVAILABLE:
            logger.error("feedparser library not available")
            return []
        
        if not self.validate_symbol(symbol):
            logger.error(f"Invalid symbol: {symbol}")
            return []
        
        start_time = time.time()
        articles = []
        
        try:
            logger.debug(f"Fetching Google News for {symbol}")
            
            # Build search query
            search_query = query or symbol
            search_url = self._build_search_url(search_query, language, country)
            
            # Fetch RSS feed with retry logic
            feed_data = self._fetch_feed_with_retry(search_url)
            
            # Process feed entries
            for entry in feed_data.entries[:limit]:
                try:
                    article = self._process_feed_entry(entry, symbol)
                    if article:
                        articles.append(article)
                except Exception as e:
                    logger.warning(f"Failed to process feed entry: {e}")
                    continue
            
            processing_time_ms = (time.time() - start_time) * 1000
            self._log_fetch_stats(symbol, len(articles), processing_time_ms)
            
            return articles
            
        except Exception as e:
            return self._handle_fetch_error(e, symbol)
    
    def _build_search_url(
        self, 
        query: str, 
        language: str, 
        country: str
    ) -> str:
        """
        Build Google News search URL.
        
        Args:
            query: Search query
            language: Language code
            country: Country code
            
        Returns:
            Complete search URL
        """
        encoded_query = quote_plus(query)
        url = f"{self._base_url}?q={encoded_query}&hl={language}&gl={country}&ceid={country}:en"
        
        logger.debug(f"Built Google News URL: {url}")
        return url
    
    def _fetch_feed_with_retry(self, url: str) -> Any:
        """Fetch RSS feed with retry logic."""
        last_exception = None
        
        for attempt in range(self._max_retries + 1):
            try:
                logger.debug(f"Fetching RSS feed (attempt {attempt + 1})")
                
                # Set custom user agent and timeout
                headers = {
                    'User-Agent': self._user_agent,
                    'Accept': 'application/rss+xml, application/xml, text/xml'
                }
                
                # Use feedparser with custom headers
                feed = feedparser.parse(url, request_headers=headers)
                
                if feed.bozo and hasattr(feed, 'bozo_exception'):
                    logger.warning(f"Feed parsing warning: {feed.bozo_exception}")
                
                if not hasattr(feed, 'entries') or len(feed.entries) == 0:
                    logger.warning("No entries found in RSS feed")
                    return feedparser.FeedParserDict({'entries': []})
                
                logger.debug(f"Successfully parsed RSS feed with {len(feed.entries)} entries")
                return feed
                
            except Exception as e:
                last_exception = e
                
                if not self._should_retry(attempt, e):
                    break
                
                # Exponential backoff
                wait_time = (2 ** attempt) * 0.5
                logger.debug(f"Retrying RSS fetch in {wait_time:.1f}s (attempt {attempt + 1})")
                time.sleep(wait_time)
        
        raise last_exception or Exception("All retry attempts failed")
    
    def _process_feed_entry(
        self, 
        entry: Any, 
        symbol: str
    ) -> Optional[NewsArticle]:
        """
        Process a single RSS feed entry.
        
        Args:
            entry: RSS feed entry object
            symbol: Stock ticker symbol
            
        Returns:
            NewsArticle object or None if processing fails
        """
        try:
            title = getattr(entry, 'title', '').strip()
            if not title:
                logger.debug("Skipping feed entry without title")
                return None
            
            # Get content (summary or description)
            content = ''
            if hasattr(entry, 'summary'):
                content = entry.summary.strip()
            elif hasattr(entry, 'description'):
                content = entry.description.strip()
            
            if not content:
                content = title  # Use title as content if no summary
            
            # Get URL
            url = getattr(entry, 'link', '').strip()
            if not url:
                logger.debug(f"Skipping feed entry without URL: {title[:50]}")
                return None
            
            # Parse publication date
            published_date = self._parse_published_date(entry)
            
            # Extract metadata
            metadata = {
                'guid': getattr(entry, 'guid', ''),
                'source_url': self._extract_source_url(entry),
                'language': getattr(entry, 'language', ''),
                'symbol_searched': symbol
            }
            
            return self._create_article(
                title=title,
                content=content,
                url=url,
                published_date=published_date,
                metadata=metadata
            )
            
        except Exception as e:
            logger.error(f"Error processing Google News feed entry: {e}")
            return None
    
    def _parse_published_date(self, entry: Any) -> datetime:
        """
        Parse publication date from feed entry.
        
        Args:
            entry: RSS feed entry
            
        Returns:
            Publication date
        """
        try:
            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                return datetime(*entry.published_parsed[:6])
            elif hasattr(entry, 'published'):
                # Try to parse string date
                import dateutil.parser
                return dateutil.parser.parse(entry.published)
        except Exception as e:
            logger.debug(f"Could not parse publication date: {e}")
        
        # Fallback to current time
        return datetime.now()
    
    def _extract_source_url(self, entry: Any) -> str:
        """Extract original source URL from Google News entry."""
        try:
            if hasattr(entry, 'source') and hasattr(entry.source, 'href'):
                return entry.source.href
        except Exception:
            pass
        return ''
    
    def validate_symbol(self, symbol: str) -> bool:
        """Validate if symbol can be used for Google News search."""
        if not super().validate_symbol(symbol):
            return False
        
        # Google News is more flexible with search terms
        symbol = symbol.strip()
        return len(symbol) >= 1 and len(symbol) <= 100
    
    def _validate_source_specific_config(self, config: Dict[str, Any]) -> List[str]:
        """Validate Google News specific configuration."""
        issues = []
        
        if 'language' in config:
            lang = config['language']
            if not isinstance(lang, str) or len(lang) < 2:
                issues.append("Language must be a valid language code")
        
        if 'country' in config:
            country = config['country']
            if not isinstance(country, str) or len(country) != 2:
                issues.append("Country must be a 2-character country code")
        
        return issues
    
    def _get_source_specific_schema(self) -> Optional[Dict[str, Any]]:
        """Get Google News specific configuration schema."""
        return {
            'properties': {
                'language': {
                    'type': 'string',
                    'description': 'Language code (e.g., en-US)',
                    'default': 'en-US',
                    'pattern': '^[a-z]{2}-[A-Z]{2}$'
                },
                'country': {
                    'type': 'string',
                    'description': 'Country code (e.g., US)',
                    'default': 'US',
                    'pattern': '^[A-Z]{2}$'
                },
                'custom_query_template': {
                    'type': 'string',
                    'description': 'Template for search queries ({symbol} will be replaced)',
                    'default': '{symbol}'
                }
            }
        }
    
    def get_supported_parameters(self) -> List[str]:
        """Get list of supported parameters."""
        return super().get_supported_parameters() + [
            'query', 'language', 'country', 'custom_query_template'
        ]
    
    def __str__(self) -> str:
        """String representation."""
        status = "available" if self.is_available() else "unavailable"
        return f"GoogleNewsSource({status})"
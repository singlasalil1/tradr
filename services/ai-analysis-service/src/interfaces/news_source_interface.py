"""
News source interface definitions.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime
from dataclasses import dataclass

from .base_types import NewsArticle


class INewsSource(ABC):
    """Interface for news data sources."""
    
    @abstractmethod
    def get_source_name(self) -> str:
        """Return the name of this news source."""
        pass
    
    @abstractmethod
    def fetch_news(
        self, 
        symbol: str, 
        limit: int = 20,
        **kwargs
    ) -> List[NewsArticle]:
        """
        Fetch news articles for a given symbol.
        
        Args:
            symbol: Stock ticker symbol
            limit: Maximum number of articles to return
            **kwargs: Additional source-specific parameters
            
        Returns:
            List of NewsArticle objects
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the news source is currently available."""
        pass
    
    @abstractmethod
    def get_rate_limit(self) -> Dict[str, Any]:
        """
        Get rate limiting information.
        
        Returns:
            Dictionary with rate limit details
        """
        pass
    
    def validate_symbol(self, symbol: str) -> bool:
        """
        Validate if symbol is supported by this source.
        Default implementation accepts all symbols.
        """
        return True
    
    def get_supported_parameters(self) -> List[str]:
        """Get list of supported parameters for fetch_news method."""
        return ['limit']


class INewsAggregator(ABC):
    """Interface for news aggregation services."""
    
    @abstractmethod
    def add_source(self, source: INewsSource) -> None:
        """Add a news source to the aggregator."""
        pass
    
    @abstractmethod
    def remove_source(self, source_name: str) -> bool:
        """Remove a news source from the aggregator."""
        pass
    
    @abstractmethod
    def fetch_from_all_sources(
        self, 
        symbol: str, 
        **kwargs
    ) -> Dict[str, List[NewsArticle]]:
        """Fetch news from all registered sources."""
        pass
    
    @abstractmethod
    def fetch_deduplicated(
        self, 
        symbol: str, 
        max_articles: int = 50,
        **kwargs
    ) -> List[NewsArticle]:
        """Fetch and deduplicate news from all sources."""
        pass


class INewsCache(ABC):
    """Interface for news caching mechanisms."""
    
    @abstractmethod
    def get(self, key: str) -> Optional[List[NewsArticle]]:
        """Retrieve cached news articles."""
        pass
    
    @abstractmethod
    def set(
        self, 
        key: str, 
        articles: List[NewsArticle], 
        ttl_seconds: int = 300
    ) -> None:
        """Cache news articles."""
        pass
    
    @abstractmethod
    def clear(self, pattern: Optional[str] = None) -> None:
        """Clear cache entries."""
        pass
    
    @abstractmethod
    def is_enabled(self) -> bool:
        """Check if caching is enabled."""
        pass
"""
Simple mock news source for testing without complex templates.
"""

import logging
import random
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from .base import BaseNewsSource
from ..interfaces.base_types import NewsArticle

logger = logging.getLogger(__name__)


class SimpleMockNewsSource(BaseNewsSource):
    """
    Simple mock news source that generates basic financial news articles.
    No complex templates - just straightforward article generation.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize simple mock news source."""
        super().__init__(config)
        
        self._rate_limit_info = {
            'requests_per_minute': 1000,
            'requests_per_hour': 60000,
            'requests_per_day': 1440000,
            'concurrent_requests': 100
        }
    
    def get_source_name(self) -> str:
        """Return the name of this news source."""
        return "simple_mock"
    
    def is_available(self) -> bool:
        """Mock source is always available."""
        return True
    
    def fetch_news(
        self, 
        symbol: str, 
        limit: int = 20,
        **kwargs
    ) -> List[NewsArticle]:
        """Generate simple mock news articles."""
        if not self.validate_symbol(symbol):
            logger.error(f"Invalid symbol: {symbol}")
            return []
        
        articles = []
        
        # Simple article templates
        templates = [
            {
                'title': f"{symbol} Reports Strong Quarterly Results",
                'content': f"{symbol} announced strong quarterly earnings with revenue growth exceeding expectations. The company posted solid performance across all business segments with improved profit margins."
            },
            {
                'title': f"{symbol} Announces New Strategic Initiative", 
                'content': f"{symbol} unveiled a new strategic initiative focused on market expansion and operational excellence. Management expects the initiative to drive long-term value creation."
            },
            {
                'title': f"Analysts Upgrade {symbol} Rating",
                'content': f"Financial analysts upgraded {symbol} stock rating citing strong fundamentals and positive industry outlook. The company continues to execute on its strategic roadmap effectively."
            },
            {
                'title': f"{symbol} Faces Market Challenges",
                'content': f"{symbol} reported some headwinds in the current market environment. The company is implementing measures to address operational challenges and maintain competitive positioning."
            },
            {
                'title': f"{symbol} Expands Market Presence", 
                'content': f"{symbol} announced expansion into new markets as part of its growth strategy. The initiative is expected to strengthen the company's market position and drive revenue growth."
            }
        ]
        
        for i in range(min(limit, len(templates))):
            template = templates[i % len(templates)]
            
            # Create article with simple template
            article = self._create_article(
                title=template['title'],
                content=template['content'],
                url=f"https://mock-news.com/{symbol.lower()}-news-{i}",
                published_date=datetime.now() - timedelta(hours=random.randint(1, 72)),
                metadata={
                    'template_id': i % len(templates),
                    'mock_article': True,
                    'symbol': symbol
                }
            )
            
            articles.append(article)
        
        return articles
    
    def validate_symbol(self, symbol: str) -> bool:
        """Simple symbol validation."""
        if not symbol or not symbol.strip():
            return False
        
        symbol = symbol.strip()
        return 1 <= len(symbol) <= 10 and symbol.replace('.', '').replace('-', '').isalnum()
    
    def __str__(self) -> str:
        """String representation."""
        return "SimpleMockNewsSource(always_available)"
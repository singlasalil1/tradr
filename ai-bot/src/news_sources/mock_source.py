"""
Mock news source for testing and demonstration purposes.
"""

import logging
import random
import time
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from .base import BaseNewsSource
from ..interfaces.base_types import NewsArticle

logger = logging.getLogger(__name__)


class MockNewsSource(BaseNewsSource):
    """
    Mock news source that generates realistic-looking financial news articles.
    Useful for testing, demos, and development when external APIs are not available.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize mock news source."""
        super().__init__(config)
        
        # Mock source has no real rate limits but simulate them
        self._rate_limit_info = {
            'requests_per_minute': 1000,
            'requests_per_hour': 60000,
            'requests_per_day': 1440000,
            'concurrent_requests': 100
        }
        
        # Templates for generating mock articles
        self._news_templates = self._initialize_news_templates()
    
    def get_source_name(self) -> str:
        """Return the name of this news source."""
        return "mock_news"
    
    def is_available(self) -> bool:
        """Mock source is always available."""
        return True
    
    def fetch_news(
        self, 
        symbol: str, 
        limit: int = 20,
        sentiment_bias: Optional[str] = None,
        time_range_hours: int = 168,  # 1 week default
        **kwargs
    ) -> List[NewsArticle]:
        """
        Generate mock news articles.
        
        Args:
            symbol: Stock ticker symbol
            limit: Maximum number of articles to return
            sentiment_bias: 'positive', 'negative', or None for random
            time_range_hours: Time range for article dates
            **kwargs: Additional parameters
            
        Returns:
            List of mock NewsArticle objects
        """
        if not self.validate_symbol(symbol):
            logger.error(f"Invalid symbol: {symbol}")
            return []
        
        start_time = time.time()
        
        logger.debug(f"Generating {limit} mock articles for {symbol}")
        
        articles = []
        
        # Simulate some processing time
        time.sleep(random.uniform(0.1, 0.3))
        
        for i in range(limit):
            try:
                article = self._generate_mock_article(
                    symbol, 
                    i, 
                    sentiment_bias, 
                    time_range_hours
                )
                articles.append(article)
            except Exception as e:
                logger.warning(f"Failed to generate mock article {i}: {e}")
                continue
        
        processing_time_ms = (time.time() - start_time) * 1000
        self._log_fetch_stats(symbol, len(articles), processing_time_ms)
        
        return articles
    
    def _initialize_news_templates(self) -> Dict[str, Dict[str, Any]]:
        """Initialize templates for generating mock news."""
        return {
            'earnings_beat': {
                'sentiment': 'positive',
                'title_template': "{symbol} Reports Strong Q{quarter} Earnings, Beats Expectations",
                'content_template': "{symbol} announced its {quarter_text} earnings today, reporting revenue growth of {revenue_growth}% year-over-year. The company's net income increased by {profit_growth}%, driven by strong performance in its core business segments. Management {guidance_action} guidance for the upcoming fiscal year, citing {reason}.",
                'metadata': {'event_type': 'earnings', 'impact': 'positive'}
            },
            'earnings_miss': {
                'sentiment': 'negative',
                'title_template': "{symbol} Misses Earnings Expectations, Shares Drop",
                'content_template': "{symbol} reported {quarter_text} earnings that fell short of analyst expectations. Revenue declined {revenue_decline}% compared to the same period last year. The company cited {challenge} as primary factors affecting performance. CEO {ceo_action} during the earnings call.",
                'metadata': {'event_type': 'earnings', 'impact': 'negative'}
            },
            'analyst_upgrade': {
                'sentiment': 'positive',
                'title_template': "{symbol} Stock Upgraded by {analyst_firm} to {rating}",
                'content_template': "{analyst_firm} upgraded {symbol} stock rating to '{rating}' from '{old_rating}', with a revised price target of ${price_target}. The analyst cited {upgrade_reason} as key factors supporting the upgrade. The stock has {stock_performance} over the past {time_period}.",
                'metadata': {'event_type': 'analyst_action', 'impact': 'positive'}
            },
            'regulatory_news': {
                'sentiment': 'negative',
                'title_template': "{symbol} Faces Regulatory Investigation Over {issue}",
                'content_template': "Regulatory authorities have initiated a {investigation_type} investigation into {symbol}'s {business_area}. The probe follows {complaint_source} about potential violations of {regulation_type}. {symbol} stated it is fully cooperating with regulators and believes its practices comply with all applicable laws.",
                'metadata': {'event_type': 'regulatory', 'impact': 'negative'}
            },
            'partnership': {
                'sentiment': 'positive',
                'title_template': "{symbol} Announces Strategic Partnership with {partner}",
                'content_template': "{symbol} has entered into a strategic partnership with {partner} expected to drive growth in {market_area}. The {partnership_duration} collaboration focuses on {focus_area} and is expected to generate ${revenue_impact} in additional revenue over {timeframe}.",
                'metadata': {'event_type': 'partnership', 'impact': 'positive'}
            },
            'product_launch': {
                'sentiment': 'positive', 
                'title_template': "{symbol} Launches {product_name}, Targets {market_size} Market",
                'content_template': "{symbol} today announced the launch of {product_name}, a {product_description}. The product targets the ${market_size} {market_name} market and is expected to {business_impact}. Initial customer response has been {reception} according to {source}.",
                'metadata': {'event_type': 'product_launch', 'impact': 'positive'}
            },
            'management_change': {
                'sentiment': 'neutral',
                'title_template': "{symbol} Appoints {new_exec} as New {position}",
                'content_template': "{symbol} announced that {new_exec} has been appointed as {position}, effective {effective_date}. {new_exec} brings {experience} years of experience in {industry}. The appointment comes as {symbol} focuses on {strategic_focus}.",
                'metadata': {'event_type': 'management', 'impact': 'neutral'}
            }
        }
    
    def _generate_mock_article(
        self,
        symbol: str,
        index: int,
        sentiment_bias: Optional[str],
        time_range_hours: int
    ) -> NewsArticle:
        """Generate a single mock article."""
        
        # Select template based on sentiment bias or randomly
        if sentiment_bias:
            templates = {k: v for k, v in self._news_templates.items() 
                        if v['sentiment'] == sentiment_bias or v['sentiment'] == 'neutral'}
        else:
            templates = self._news_templates
        
        template_key = random.choice(list(templates.keys()))
        template = templates[template_key]
        
        # Generate article data
        title = self._generate_title(template, symbol)
        content = self._generate_content(template, symbol)
        url = self._generate_url(symbol, template_key, index)
        published_date = self._generate_published_date(time_range_hours)
        
        # Add metadata
        metadata = template['metadata'].copy()
        metadata.update({
            'mock_template': template_key,
            'mock_index': index,
            'sentiment_bias': sentiment_bias,
            'generated_at': datetime.now().isoformat()
        })
        
        return self._create_article(
            title=title,
            content=content,
            url=url,
            published_date=published_date,
            metadata=metadata
        )
    
    def _generate_title(self, template: Dict[str, Any], symbol: str) -> str:
        """Generate article title from template."""
        title_template = template['title_template']
        
        # Generate replacement values
        replacements = {
            'symbol': symbol,
            'quarter': random.choice(['Q1', 'Q2', 'Q3', 'Q4']),
            'analyst_firm': random.choice([
                'Goldman Sachs', 'Morgan Stanley', 'JPMorgan', 'Credit Suisse',
                'Bank of America', 'Wells Fargo', 'Citigroup'
            ]),
            'rating': random.choice(['Buy', 'Strong Buy', 'Overweight']),
            'issue': random.choice([
                'Data Privacy Practices', 'Market Manipulation', 'Accounting Practices',
                'Environmental Compliance', 'Labor Practices'
            ]),
            'partner': random.choice([
                'Microsoft', 'Amazon', 'Google', 'Meta', 'IBM', 'Oracle'
            ]),
            'product_name': f"{symbol} {random.choice(['Pro', 'Plus', 'Max', 'Elite', 'Prime'])}",
            'market_size': f"{random.randint(1, 50)}B",
            'market_name': random.choice(['technology', 'healthcare', 'finance', 'entertainment']),
            'new_exec': random.choice([
                'John Smith', 'Sarah Johnson', 'Michael Brown', 'Jennifer Davis',
                'Robert Wilson', 'Lisa Anderson', 'David Miller'
            ]),
            'position': random.choice(['CEO', 'CFO', 'CTO', 'COO', 'Chief Strategy Officer'])
        }
        
        try:
            return title_template.format(**replacements)
        except KeyError as e:
            # If a key is missing, use a generic replacement
            missing_key = str(e).strip("'")
            replacements[missing_key] = f"[{missing_key}]"
            return title_template.format(**replacements)
    
    def _generate_content(self, template: Dict[str, Any], symbol: str) -> str:
        """Generate article content from template."""
        content_template = template['content_template']
        
        # Generate replacement values
        replacements = {
            'symbol': symbol,
            'quarter_text': random.choice(['first quarter', 'second quarter', 'third quarter', 'fourth quarter']),
            'revenue_growth': random.randint(5, 25),
            'profit_growth': random.randint(3, 20),
            'guidance_action': random.choice(['raised', 'maintained', 'updated']),
            'reason': random.choice([
                'improved market conditions and successful cost optimization initiatives',
                'strong demand in key markets and operational excellence',
                'favorable industry trends and strategic investments'
            ]),
            'revenue_decline': random.randint(2, 15),
            'challenge': random.choice([
                'supply chain disruptions and increased competition',
                'regulatory headwinds and market volatility',
                'higher input costs and operational challenges'
            ]),
            'ceo_action': random.choice([
                'emphasized the company\'s resilience and long-term strategy',
                'outlined plans for operational improvements',
                'discussed initiatives to drive future growth'
            ]),
            'analyst_firm': random.choice(['Goldman Sachs', 'Morgan Stanley', 'JPMorgan']),
            'old_rating': 'Hold',
            'price_target': random.randint(100, 300),
            'upgrade_reason': random.choice([
                'strong fundamentals and positive industry outlook',
                'successful execution of strategic initiatives',
                'improving market position and financial metrics'
            ]),
            'stock_performance': random.choice(['gained', 'outperformed', 'risen']),
            'time_period': random.choice(['past month', 'past quarter', 'past six months']),
            'investigation_type': random.choice(['preliminary', 'formal', 'comprehensive']),
            'business_area': random.choice(['data handling practices', 'trading activities', 'disclosure procedures']),
            'complaint_source': random.choice(['consumer groups', 'industry regulators', 'whistleblower reports']),
            'regulation_type': random.choice(['data protection regulations', 'financial disclosure rules', 'anti-trust laws']),
            'partnership_duration': random.choice(['multi-year', 'five-year', 'long-term']),
            'market_area': random.choice(['emerging markets', 'cloud services', 'artificial intelligence']),
            'focus_area': random.choice(['technology innovation', 'market expansion', 'customer experience']),
            'revenue_impact': f"{random.randint(50, 500)}M",
            'timeframe': random.choice(['the next three years', 'five years', 'the medium term']),
            'product_description': random.choice([
                'next-generation software platform',
                'innovative hardware solution', 
                'advanced analytics tool'
            ]),
            'business_impact': random.choice([
                'capture significant market share',
                'drive revenue growth',
                'enhance competitive positioning'
            ]),
            'reception': random.choice(['positive', 'encouraging', 'strong']),
            'source': random.choice(['company executives', 'industry analysts', 'early customers']),
            'experience': random.randint(15, 30),
            'industry': random.choice(['technology', 'finance', 'healthcare', 'manufacturing']),
            'effective_date': random.choice(['immediately', 'next month', 'Q1 2024']),
            'strategic_focus': random.choice([
                'digital transformation',
                'operational excellence', 
                'market expansion'
            ])
        }
        
        try:
            return content_template.format(**replacements)
        except KeyError as e:
            # If a key is missing, use a generic replacement
            missing_key = str(e).strip("'")
            replacements[missing_key] = f"[{missing_key}]"
            return content_template.format(**replacements)
    
    def _generate_url(self, symbol: str, template_key: str, index: int) -> str:
        """Generate a mock URL for the article."""
        base_urls = [
            'https://finance.mock-news.com',
            'https://business.mock-times.com',
            'https://markets.mock-journal.com',
            'https://mock-financial-news.com'
        ]
        
        base_url = random.choice(base_urls)
        url_slug = f"{symbol.lower()}-{template_key.replace('_', '-')}-{index}"
        
        return f"{base_url}/articles/{url_slug}"
    
    def _generate_published_date(self, time_range_hours: int) -> datetime:
        """Generate a realistic publication date within the specified range."""
        now = datetime.now()
        
        # Generate random time within range
        hours_ago = random.uniform(0, time_range_hours)
        published_date = now - timedelta(hours=hours_ago)
        
        # Round to nearest minute for realism
        published_date = published_date.replace(second=0, microsecond=0)
        
        return published_date
    
    def validate_symbol(self, symbol: str) -> bool:
        """Mock source accepts any reasonable symbol."""
        if not symbol or not symbol.strip():
            return False
        
        symbol = symbol.strip()
        return 1 <= len(symbol) <= 10 and symbol.replace('.', '').replace('-', '').isalnum()
    
    def _get_source_specific_schema(self) -> Optional[Dict[str, Any]]:
        """Get mock source specific configuration schema."""
        return {
            'properties': {
                'sentiment_bias': {
                    'type': 'string',
                    'enum': ['positive', 'negative', None],
                    'description': 'Bias towards positive or negative news'
                },
                'time_range_hours': {
                    'type': 'integer',
                    'minimum': 1,
                    'maximum': 8760,  # 1 year
                    'description': 'Time range for article publication dates',
                    'default': 168
                },
                'realistic_delays': {
                    'type': 'boolean',
                    'description': 'Add realistic processing delays',
                    'default': True
                }
            }
        }
    
    def get_supported_parameters(self) -> List[str]:
        """Get list of supported parameters."""
        return super().get_supported_parameters() + [
            'sentiment_bias', 'time_range_hours', 'realistic_delays'
        ]
    
    def __str__(self) -> str:
        """String representation."""
        return "MockNewsSource(always_available)"
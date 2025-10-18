"""
Sentiment analysis module for financial news.
"""

import logging
import json
from typing import List, Dict, Any, Optional, Type
from datetime import datetime

from .base import BaseAnalysisModule
from ..interfaces.analyzer_interface import ILLMProvider
from ..interfaces.base_types import NewsArticle, SentimentResult

logger = logging.getLogger(__name__)


class SentimentAnalysisModule(BaseAnalysisModule):
    """
    Sentiment analysis module specializing in financial sentiment analysis.
    Uses LLM to analyze sentiment with financial context awareness.
    """
    
    def __init__(
        self,
        llm_provider: ILLMProvider,
        config: Optional[Dict[str, Any]] = None
    ):
        """Initialize sentiment analysis module."""
        super().__init__(llm_provider, config)
        
        if not llm_provider:
            raise ValueError("Sentiment analysis module requires LLM provider")
        
        self._financial_keywords = self._initialize_financial_keywords()
        self._sentiment_prompts = self._initialize_sentiment_prompts()
    
    def get_module_name(self) -> str:
        """Return the name of this analysis module."""
        return "sentiment_analysis"
    
    def get_required_parameters(self) -> List[str]:
        """Get list of required parameters for analysis."""
        return ['symbol']
    
    def get_supported_result_types(self) -> List[Type]:
        """Get list of supported result types."""
        return [SentimentResult]
    
    def _perform_analysis(
        self,
        articles: List[NewsArticle],
        symbol: str,
        **kwargs
    ) -> SentimentResult:
        """
        Perform sentiment analysis on news articles.
        
        Args:
            articles: List of preprocessed news articles
            symbol: Stock ticker symbol
            **kwargs: Additional parameters
            
        Returns:
            SentimentResult object
        """
        try:
            # Prepare prompt for LLM
            prompt = self._prepare_sentiment_prompt(articles, symbol)
            
            # Get response from LLM
            response = self._llm_provider.generate_structured_response(
                prompt=prompt,
                response_schema=self._get_response_schema(),
                max_tokens=1000,
                temperature=0.1
            )
            
            # Extract and validate sentiment data
            sentiment_data = self._extract_sentiment_data(response)
            
            # Create result
            return SentimentResult(
                module_name=self.get_module_name(),
                timestamp=datetime.now(),
                confidence=sentiment_data['confidence'],
                processing_time_ms=0.0,  # Will be set by base class
                sentiment_score=sentiment_data['sentiment_score'],
                sentiment_label=sentiment_data['sentiment_label'],
                key_phrases=sentiment_data['key_phrases'],
                risk_indicators=sentiment_data['risk_indicators'],
                opportunity_signals=sentiment_data['opportunity_signals'],
                metadata={
                    'articles_analyzed': len(articles),
                    'symbol': symbol,
                    'analysis_method': 'llm_based'
                }
            )
            
        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")
            # Return neutral sentiment on error
            return SentimentResult(
                module_name=self.get_module_name(),
                timestamp=datetime.now(),
                confidence=0.0,
                processing_time_ms=0.0,
                sentiment_score=0.0,
                sentiment_label='neutral',
                key_phrases=[],
                risk_indicators=[],
                opportunity_signals=[],
                metadata={
                    'error': str(e),
                    'articles_analyzed': len(articles),
                    'symbol': symbol
                }
            )
    
    def _initialize_financial_keywords(self) -> Dict[str, List[str]]:
        """Initialize financial keywords for sentiment analysis."""
        return {
            'positive': [
                'profit', 'growth', 'increase', 'beats', 'exceeds', 'strong',
                'robust', 'solid', 'outperform', 'upgrade', 'optimistic',
                'bullish', 'rally', 'surge', 'gain', 'revenue', 'earnings'
            ],
            'negative': [
                'loss', 'decline', 'decrease', 'misses', 'falls', 'weak',
                'poor', 'disappointing', 'underperform', 'downgrade', 'pessimistic',
                'bearish', 'crash', 'plunge', 'drop', 'deficit', 'shortfall'
            ],
            'financial_metrics': [
                'eps', 'revenue', 'profit', 'margin', 'cash flow', 'debt',
                'equity', 'assets', 'liabilities', 'roe', 'roi', 'ebitda'
            ],
            'market_events': [
                'earnings', 'guidance', 'dividend', 'split', 'merger',
                'acquisition', 'ipo', 'buyback', 'restructuring'
            ]
        }
    
    def _initialize_sentiment_prompts(self) -> Dict[str, str]:
        """Initialize sentiment analysis prompts."""
        return {
            'main_prompt': """You are a financial sentiment analysis expert. Analyze the following news articles about {symbol} and provide detailed sentiment insights.

Focus on:
- Overall sentiment impact on stock price (-1 to 1, where -1 is very negative, 1 is very positive)
- Financial performance indicators and market implications
- Key phrases that drive sentiment (actual quotes from articles)
- Risk factors that could negatively impact the stock
- Opportunity indicators that could positively impact the stock

Consider these financial contexts:
- Earnings performance vs expectations
- Revenue and profit trends
- Management guidance and strategy
- Market position and competition
- Regulatory and legal developments
- Industry trends and macroeconomic factors

Provide your analysis in the specified JSON format with high confidence scores only for clear sentiment signals.

News Articles:
{articles_text}""",
            
            'validation_prompt': """Review this sentiment analysis for {symbol} and validate:
1. Is the sentiment score (-1 to 1) appropriate for the news content?
2. Are the key phrases actually present in the articles?
3. Do the risk/opportunity factors align with the content?
4. Is the confidence level justified?

Analysis to validate:
{analysis_data}

Provide validation feedback and suggest corrections if needed."""
        }
    
    def _prepare_sentiment_prompt(
        self,
        articles: List[NewsArticle],
        symbol: str
    ) -> str:
        """Prepare sentiment analysis prompt for LLM."""
        # Format articles for prompt
        articles_text = []
        for i, article in enumerate(articles[:10], 1):  # Limit to 10 articles
            article_text = f"Article {i}:\n"
            article_text += f"Title: {article.title}\n"
            article_text += f"Content: {article.content[:800]}...\n"
            article_text += f"Source: {article.source}\n"
            article_text += f"Date: {article.published_date.strftime('%Y-%m-%d %H:%M')}\n"
            articles_text.append(article_text)
        
        return self._sentiment_prompts['main_prompt'].format(
            symbol=symbol,
            articles_text='\n\n'.join(articles_text)
        )
    
    def _get_response_schema(self) -> Dict[str, Any]:
        """Get JSON schema for LLM response."""
        return {
            "type": "object",
            "properties": {
                "sentiment_score": {
                    "type": "number",
                    "minimum": -1.0,
                    "maximum": 1.0,
                    "description": "Overall sentiment score from -1 (very negative) to 1 (very positive)"
                },
                "sentiment_label": {
                    "type": "string",
                    "enum": ["very_negative", "negative", "neutral", "positive", "very_positive"],
                    "description": "Categorical sentiment label"
                },
                "confidence": {
                    "type": "number",
                    "minimum": 0.0,
                    "maximum": 1.0,
                    "description": "Confidence in the sentiment analysis (0-1)"
                },
                "key_phrases": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Key phrases from articles that influenced sentiment"
                },
                "risk_indicators": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Risk factors that could negatively impact stock price"
                },
                "opportunity_signals": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Positive signals that could boost stock price"
                },
                "reasoning": {
                    "type": "string",
                    "description": "Brief explanation of sentiment analysis reasoning"
                }
            },
            "required": [
                "sentiment_score", "sentiment_label", "confidence",
                "key_phrases", "risk_indicators", "opportunity_signals"
            ]
        }
    
    def _extract_sentiment_data(self, llm_response: Dict[str, Any]) -> Dict[str, Any]:
        """Extract and validate sentiment data from LLM response."""
        # Set defaults
        sentiment_data = {
            'sentiment_score': 0.0,
            'sentiment_label': 'neutral',
            'confidence': 0.0,
            'key_phrases': [],
            'risk_indicators': [],
            'opportunity_signals': []
        }
        
        try:
            # Extract sentiment score
            if 'sentiment_score' in llm_response:
                score = float(llm_response['sentiment_score'])
                sentiment_data['sentiment_score'] = max(-1.0, min(1.0, score))
            
            # Extract sentiment label
            if 'sentiment_label' in llm_response:
                sentiment_data['sentiment_label'] = llm_response['sentiment_label']
            
            # Extract confidence
            if 'confidence' in llm_response:
                confidence = float(llm_response['confidence'])
                sentiment_data['confidence'] = max(0.0, min(1.0, confidence))
            
            # Extract lists
            for field in ['key_phrases', 'risk_indicators', 'opportunity_signals']:
                if field in llm_response and isinstance(llm_response[field], list):
                    sentiment_data[field] = [
                        str(item) for item in llm_response[field]
                        if item and str(item).strip()
                    ]
            
            # Validate consistency
            self._validate_sentiment_consistency(sentiment_data)
            
        except Exception as e:
            logger.warning(f"Error extracting sentiment data: {e}")
            # Return defaults on error
        
        return sentiment_data
    
    def _validate_sentiment_consistency(self, sentiment_data: Dict[str, Any]) -> None:
        """Validate consistency of sentiment analysis results."""
        score = sentiment_data['sentiment_score']
        label = sentiment_data['sentiment_label']
        
        # Map score to expected label
        if score >= 0.6:
            expected_label = 'positive' if score < 0.8 else 'very_positive'
        elif score <= -0.6:
            expected_label = 'negative' if score > -0.8 else 'very_negative'
        else:
            expected_label = 'neutral'
        
        # Adjust confidence if label doesn't match score
        if label != expected_label:
            logger.warning(
                f"Sentiment label '{label}' inconsistent with score {score:.2f}. "
                f"Expected '{expected_label}'"
            )
            # Reduce confidence for inconsistent results
            sentiment_data['confidence'] *= 0.7
    
    def _validate_module_specific_config(self, config: Dict[str, Any]) -> List[str]:
        """Validate sentiment analysis specific configuration."""
        issues = []
        
        if 'sentiment_threshold' in config:
            threshold = config['sentiment_threshold']
            if not -1 <= threshold <= 1:
                issues.append("Sentiment threshold must be between -1 and 1")
        
        if 'min_key_phrases' in config:
            min_phrases = config['min_key_phrases']
            if min_phrases < 0:
                issues.append("Minimum key phrases cannot be negative")
        
        return issues
    
    def _get_module_specific_schema(self) -> Optional[Dict[str, Any]]:
        """Get sentiment analysis specific configuration schema."""
        return {
            'properties': {
                'sentiment_threshold': {
                    'type': 'number',
                    'minimum': -1.0,
                    'maximum': 1.0,
                    'description': 'Minimum sentiment score to consider significant',
                    'default': 0.3
                },
                'min_key_phrases': {
                    'type': 'integer',
                    'minimum': 0,
                    'description': 'Minimum number of key phrases to extract',
                    'default': 3
                },
                'include_reasoning': {
                    'type': 'boolean',
                    'description': 'Include reasoning in analysis results',
                    'default': True
                }
            }
        }
    
    def _get_module_version(self) -> str:
        """Get module version."""
        return "2.0.0"
    
    def __str__(self) -> str:
        """String representation."""
        return f"SentimentAnalysisModule(llm={self._llm_provider.get_provider_name() if self._llm_provider else 'None'})"
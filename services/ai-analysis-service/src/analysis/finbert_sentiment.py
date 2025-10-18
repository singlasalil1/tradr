"""
FinBERT-based sentiment analysis module for financial news.
"""

import logging
from datetime import datetime
from typing import List, Dict, Any
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
import numpy as np

from ..interfaces.base_types import NewsArticle, SentimentResult
from ..interfaces.analyzer_interface import IAnalysisModule

logger = logging.getLogger(__name__)


class FinBERTSentimentAnalyzer:
    """FinBERT-based sentiment analysis for financial texts."""
    
    def __init__(self):
        """Initialize FinBERT model and tokenizer."""
        self.model_name = "ProsusAI/finbert"
        self.tokenizer = None
        self.model = None
        self.classifier = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        try:
            self._load_model()
            logger.info(f"FinBERT model loaded successfully on {self.device}")
        except Exception as e:
            logger.error(f"Failed to load FinBERT model: {e}")
            raise
    
    def _load_model(self):
        """Load FinBERT model and tokenizer."""
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
            
            # Create pipeline for easier inference
            self.classifier = pipeline(
                "sentiment-analysis",
                model=self.model,
                tokenizer=self.tokenizer,
                device=0 if self.device == "cuda" else -1,
                return_all_scores=True
            )
            
        except Exception as e:
            logger.error(f"Error loading FinBERT model: {e}")
            raise
    
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Analyze sentiment of a single text.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with sentiment analysis results
        """
        try:
            # Clean and truncate text
            cleaned_text = self._preprocess_text(text)
            
            # Get predictions
            results = self.classifier(cleaned_text)
            
            # Process results
            sentiment_scores = {}
            for result in results[0]:
                label = result['label'].lower()
                score = result['score']
                sentiment_scores[label] = score
            
            # Calculate overall sentiment score (-1 to 1)
            positive_score = sentiment_scores.get('positive', 0)
            negative_score = sentiment_scores.get('negative', 0)
            neutral_score = sentiment_scores.get('neutral', 0)
            
            # FinBERT sentiment score calculation
            sentiment_score = positive_score - negative_score
            
            # Determine primary sentiment
            if positive_score > negative_score and positive_score > neutral_score:
                primary_sentiment = 'positive'
            elif negative_score > positive_score and negative_score > neutral_score:
                primary_sentiment = 'negative'
            else:
                primary_sentiment = 'neutral'
            
            # Calculate confidence as the highest probability
            confidence = max(positive_score, negative_score, neutral_score)
            
            return {
                'sentiment_score': sentiment_score,
                'sentiment_label': primary_sentiment,
                'confidence': confidence,
                'raw_scores': sentiment_scores,
                'positive_prob': positive_score,
                'negative_prob': negative_score,
                'neutral_prob': neutral_score
            }
            
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            return {
                'sentiment_score': 0.0,
                'sentiment_label': 'neutral',
                'confidence': 0.0,
                'raw_scores': {},
                'error': str(e)
            }
    
    def analyze_articles(self, articles: List[NewsArticle]) -> SentimentResult:
        """
        Analyze sentiment for a list of news articles.
        
        Args:
            articles: List of news articles
            
        Returns:
            SentimentResult with aggregated analysis
        """
        start_time = datetime.now()
        
        try:
            if not articles:
                return SentimentResult(
                    module_name="finbert_sentiment",
                    timestamp=datetime.now(),
                    confidence=0.0,
                    processing_time_ms=0.0,
                    sentiment_score=0.0,
                    sentiment_label="neutral"
                )
            
            article_sentiments = []
            key_phrases = []
            risk_indicators = []
            opportunity_signals = []
            
            for article in articles:
                # Analyze title and content
                title_sentiment = self.analyze_sentiment(article.title)
                content_sentiment = self.analyze_sentiment(article.content[:512])  # Limit content length
                
                # Weight title higher than content
                weighted_score = (title_sentiment['sentiment_score'] * 0.6 + 
                                content_sentiment['sentiment_score'] * 0.4)
                weighted_confidence = (title_sentiment['confidence'] * 0.6 + 
                                     content_sentiment['confidence'] * 0.4)
                
                article_sentiments.append({
                    'score': weighted_score,
                    'confidence': weighted_confidence,
                    'title': article.title
                })
                
                # Extract key phrases based on sentiment
                if weighted_score > 0.3:
                    opportunity_signals.extend(self._extract_key_phrases(article.title, positive=True))
                elif weighted_score < -0.3:
                    risk_indicators.extend(self._extract_key_phrases(article.title, positive=False))
                
                key_phrases.extend(self._extract_key_phrases(article.title))
            
            # Calculate aggregate sentiment
            if article_sentiments:
                # Weight by confidence
                total_weight = sum(s['confidence'] for s in article_sentiments)
                if total_weight > 0:
                    weighted_sentiment = sum(s['score'] * s['confidence'] for s in article_sentiments) / total_weight
                    avg_confidence = sum(s['confidence'] for s in article_sentiments) / len(article_sentiments)
                else:
                    weighted_sentiment = 0.0
                    avg_confidence = 0.0
            else:
                weighted_sentiment = 0.0
                avg_confidence = 0.0
            
            # Determine sentiment label
            if weighted_sentiment > 0.2:
                sentiment_label = "bullish"
            elif weighted_sentiment < -0.2:
                sentiment_label = "bearish"
            else:
                sentiment_label = "neutral"
            
            # Processing time
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return SentimentResult(
                module_name="finbert_sentiment",
                timestamp=datetime.now(),
                confidence=avg_confidence,
                processing_time_ms=processing_time,
                sentiment_score=weighted_sentiment,
                sentiment_label=sentiment_label,
                key_phrases=list(set(key_phrases[:10])),  # Top 10 unique phrases
                risk_indicators=list(set(risk_indicators[:5])),
                opportunity_signals=list(set(opportunity_signals[:5])),
                metadata={
                    'num_articles': len(articles),
                    'individual_sentiments': article_sentiments[:5],  # Store top 5 for debugging
                    'model_used': 'FinBERT',
                    'device': self.device
                }
            )
            
        except Exception as e:
            logger.error(f"Error in batch sentiment analysis: {e}")
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return SentimentResult(
                module_name="finbert_sentiment",
                timestamp=datetime.now(),
                confidence=0.0,
                processing_time_ms=processing_time,
                sentiment_score=0.0,
                sentiment_label="neutral",
                metadata={'error': str(e)}
            )
    
    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for FinBERT analysis."""
        if not text:
            return ""
        
        # Remove extra whitespace and limit length
        cleaned = ' '.join(text.strip().split())
        
        # FinBERT has a token limit, truncate if necessary
        max_length = 512
        if len(cleaned) > max_length:
            cleaned = cleaned[:max_length]
        
        return cleaned
    
    def _extract_key_phrases(self, text: str, positive: bool = None) -> List[str]:
        """Extract key phrases from text based on sentiment."""
        if not text:
            return []
        
        # Simple keyword extraction based on financial terms
        positive_keywords = [
            'growth', 'profit', 'revenue', 'beat', 'exceed', 'strong', 'robust',
            'expansion', 'increase', 'gain', 'rise', 'surge', 'boost', 'improve',
            'outperform', 'bullish', 'positive', 'upgrade', 'buy', 'partnership'
        ]
        
        negative_keywords = [
            'loss', 'decline', 'fall', 'drop', 'weak', 'poor', 'miss',
            'disappoint', 'concern', 'risk', 'uncertainty', 'volatility',
            'downgrade', 'sell', 'bearish', 'negative', 'crisis', 'layoff'
        ]
        
        neutral_keywords = [
            'earnings', 'report', 'quarter', 'results', 'announcement',
            'guidance', 'forecast', 'estimate', 'analyst', 'market'
        ]
        
        text_lower = text.lower()
        found_phrases = []
        
        if positive is True:
            keywords = positive_keywords
        elif positive is False:
            keywords = negative_keywords
        else:
            keywords = positive_keywords + negative_keywords + neutral_keywords
        
        for keyword in keywords:
            if keyword in text_lower:
                found_phrases.append(keyword)
        
        return found_phrases[:5]  # Return top 5 matches


class FinBERTSentimentModule(IAnalysisModule):
    """Sentiment analysis module using FinBERT."""
    
    def __init__(self):
        """Initialize the FinBERT sentiment module."""
        self.analyzer = FinBERTSentimentAnalyzer()
    
    def get_module_name(self) -> str:
        """Get module name."""
        return "finbert_sentiment"
    
    def analyze(self, articles: List[NewsArticle], symbol: str, **kwargs) -> SentimentResult:
        """
        Analyze news articles for sentiment.
        
        Args:
            articles: List of news articles
            symbol: Stock symbol being analyzed
            **kwargs: Additional parameters
            
        Returns:
            SentimentResult with analysis
        """
        return self.analyzer.analyze_articles(articles)
    
    def analyze_news(self, articles: List[NewsArticle], symbol: str, **kwargs) -> SentimentResult:
        """
        Analyze news articles for sentiment (alias for analyze).
        
        Args:
            articles: List of news articles
            symbol: Stock symbol being analyzed
            **kwargs: Additional parameters
            
        Returns:
            SentimentResult with analysis
        """
        return self.analyze(articles, symbol, **kwargs)
    
    def get_required_parameters(self) -> List[str]:
        """Get list of required parameters for analysis."""
        return []  # FinBERT doesn't need additional parameters
    
    def get_supported_result_types(self) -> List[type]:
        """Get list of supported result types this module can produce."""
        return [SentimentResult]
    
    def is_available(self) -> bool:
        """Check if module is available."""
        return self.analyzer.model is not None
    
    def is_healthy(self) -> bool:
        """Check if module is healthy."""
        return self.analyzer.model is not None and self.analyzer.tokenizer is not None
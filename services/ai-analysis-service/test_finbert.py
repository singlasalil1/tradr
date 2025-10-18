"""
Test script for FinBERT integration
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.analysis.finbert_sentiment import FinBERTSentimentModule
from src.interfaces.base_types import NewsArticle
from datetime import datetime

def test_finbert():
    """Test FinBERT sentiment analysis."""
    print("Testing FinBERT Integration...")
    
    try:
        # Initialize FinBERT module
        print("1. Initializing FinBERT module...")
        finbert_module = FinBERTSentimentModule()
        print("   ✅ FinBERT module initialized successfully")
        
        # Create test articles
        print("\n2. Creating test articles...")
        test_articles = [
            NewsArticle(
                title="Apple Reports Strong Q4 Earnings, Beats Analyst Expectations",
                content="Apple Inc. reported strong quarterly earnings today, beating analyst expectations with revenue growth of 15%.",
                url="https://example.com/apple-earnings",
                published_date=datetime.now(),
                source="Test News"
            ),
            NewsArticle(
                title="Market Volatility Concerns as Tech Stocks Decline Sharply",
                content="Technology stocks faced significant selling pressure today amid concerns about rising interest rates and market volatility.",
                url="https://example.com/tech-decline",
                published_date=datetime.now(),
                source="Test News"
            ),
            NewsArticle(
                title="Federal Reserve Maintains Interest Rates, Market Shows Mixed Response",
                content="The Federal Reserve decided to maintain current interest rates, leading to mixed reactions in the financial markets.",
                url="https://example.com/fed-rates",
                published_date=datetime.now(),
                source="Test News"
            )
        ]
        print(f"   ✅ Created {len(test_articles)} test articles")
        
        # Perform sentiment analysis
        print("\n3. Performing sentiment analysis...")
        result = finbert_module.analyze_news(test_articles, "AAPL")
        
        print(f"   ✅ Analysis completed in {result.processing_time_ms:.1f}ms")
        print(f"   📊 Overall sentiment: {result.sentiment_label}")
        print(f"   📈 Sentiment score: {result.sentiment_score:.3f}")
        print(f"   🎯 Confidence: {result.confidence:.3f}")
        print(f"   🔧 Model used: {result.metadata.get('model_used', 'Unknown')}")
        print(f"   💻 Device: {result.metadata.get('device', 'Unknown')}")
        
        if result.key_phrases:
            print(f"   🔑 Key phrases: {', '.join(result.key_phrases[:5])}")
        
        if result.opportunity_signals:
            print(f"   📈 Opportunity signals: {', '.join(result.opportunity_signals)}")
            
        if result.risk_indicators:
            print(f"   ⚠️  Risk indicators: {', '.join(result.risk_indicators)}")
        
        print("\n4. Testing individual article analysis...")
        individual_results = result.metadata.get('individual_sentiments', [])
        for i, article_result in enumerate(individual_results[:3]):
            print(f"   Article {i+1}: {article_result['title'][:50]}...")
            print(f"      Score: {article_result['score']:.3f}, Confidence: {article_result['confidence']:.3f}")
        
        print("\n✅ FinBERT integration test completed successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ FinBERT test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_finbert()
    exit(0 if success else 1)
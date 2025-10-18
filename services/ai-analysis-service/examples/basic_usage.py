"""
Basic usage example for the modular HFT news analysis system.
"""

import logging
from pathlib import Path
import sys

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.analyzer import NewsAnalyzer
from src.core.llm_provider import AnthropicLLMProvider
from src.news_sources.factory import NewsSourceFactory
from src.analysis.sentiment import SentimentAnalysisModule

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Demonstrate basic usage of the system."""
    print("=" * 60)
    print("HFT NEWS ANALYSIS SYSTEM - BASIC USAGE EXAMPLE")
    print("=" * 60)
    
    try:
        # 1. Initialize LLM Provider
        print("\n1. Initializing LLM Provider...")
        
        # For demo purposes - replace with actual API key
        api_key = "your-anthropic-api-key-here"
        
        if api_key == "your-anthropic-api-key-here":
            print("⚠️  Please set your Anthropic API key in the code")
            print("   Using mock provider for demonstration...")
            # You would implement a mock provider here for demo
            llm_provider = None
        else:
            llm_provider = AnthropicLLMProvider(api_key)
            print(f"✅ LLM Provider initialized: {llm_provider.get_provider_name()}")
        
        # 2. Create News Analyzer
        print("\n2. Creating News Analyzer...")
        analyzer = NewsAnalyzer(llm_provider)
        print("✅ News Analyzer created successfully")
        
        # 3. Add News Sources
        print("\n3. Adding News Sources...")
        
        # Create mock source (always available)
        mock_source = NewsSourceFactory.create_source('mock')
        analyzer.add_news_source('mock', mock_source)
        print("✅ Mock news source added")
        
        # Try to add Yahoo Finance source
        try:
            yahoo_source = NewsSourceFactory.create_source('yahoo')
            analyzer.add_news_source('yahoo', yahoo_source)
            print("✅ Yahoo Finance source added")
        except Exception as e:
            print(f"⚠️  Yahoo Finance source failed: {e}")
        
        # 4. Add Analysis Modules
        print("\n4. Adding Analysis Modules...")
        
        if llm_provider:
            try:
                sentiment_module = SentimentAnalysisModule(llm_provider)
                analyzer.add_analysis_module(sentiment_module)
                print("✅ Sentiment analysis module added")
            except Exception as e:
                print(f"⚠️  Sentiment module failed: {e}")
        else:
            print("⚠️  Skipping LLM-based modules (no API key)")
        
        # 5. Check System Status
        print("\n5. System Status:")
        status = analyzer.get_system_status()
        print(f"   Overall Status: {status['status']}")
        print(f"   Available Sources: {status['news_sources']['available']}/{status['news_sources']['total']}")
        print(f"   Healthy Modules: {status['analysis_modules']['healthy']}/{status['analysis_modules']['total']}")
        
        # 6. Fetch News
        print("\n6. Fetching News...")
        symbol = "AAPL"
        
        try:
            news_results = analyzer.fetch_news(symbol, limit=5)
            
            total_articles = sum(len(articles) for articles in news_results.values())
            print(f"✅ Fetched {total_articles} articles for {symbol}")
            
            # Show sample articles
            for source_name, articles in news_results.items():
                print(f"\n   {source_name.upper()} ({len(articles)} articles):")
                for i, article in enumerate(articles[:2], 1):  # Show first 2
                    print(f"     {i}. {article.title[:60]}...")
                    print(f"        Published: {article.published_date.strftime('%Y-%m-%d %H:%M')}")
        
        except Exception as e:
            print(f"❌ News fetching failed: {e}")
            return
        
        # 7. Analyze News (if we have LLM provider)
        if llm_provider and analyzer.get_available_modules():
            print(f"\n7. Analyzing News for {symbol}...")
            
            try:
                # Combine all articles
                all_articles = []
                for articles in news_results.values():
                    all_articles.extend(articles)
                
                analysis_results = analyzer.analyze_news(symbol, all_articles)
                
                print(f"✅ Analysis completed with {len(analysis_results)} modules")
                
                # Show results
                for module_name, result in analysis_results.items():
                    print(f"\n   {module_name.upper()} Results:")
                    print(f"     Confidence: {result.confidence:.2f}")
                    print(f"     Processing Time: {result.processing_time_ms:.1f}ms")
                    
                    if hasattr(result, 'sentiment_score'):
                        print(f"     Sentiment Score: {result.sentiment_score:.2f}")
                        print(f"     Sentiment Label: {result.sentiment_label}")
                        
                        if result.key_phrases:
                            print(f"     Key Phrases: {', '.join(result.key_phrases[:3])}")
            
            except Exception as e:
                print(f"❌ Analysis failed: {e}")
        else:
            print("\n7. Skipping Analysis (no LLM provider or modules)")
        
        # 8. Performance Metrics
        print("\n8. Performance Metrics:")
        metrics = analyzer.get_performance_metrics()
        print(f"   Total Analyses: {metrics['total_analyses']}")
        print(f"   Success Rate: {metrics['success_rate_percent']}%")
        print(f"   Registered Sources: {metrics['registered_sources']}")
        print(f"   Registered Modules: {metrics['registered_modules']}")
        
        print("\n" + "=" * 60)
        print("✅ BASIC USAGE EXAMPLE COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        
        print(f"\nNext Steps:")
        print("1. Add your Anthropic API key for full functionality")
        print("2. Add additional news sources (NewsAPI, Alpha Vantage)")
        print("3. Create custom analysis modules")
        print("4. Implement HFT trading strategies")
        print("5. Add backtesting and performance tracking")
        
    except Exception as e:
        logger.error(f"Example failed: {e}")
        print(f"\n❌ Example failed: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
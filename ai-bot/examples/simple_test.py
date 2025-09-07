"""
Simple test to verify the modular structure works without external dependencies.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def test_imports():
    """Test that all our modules can be imported without errors."""
    print("Testing modular structure imports...")
    
    try:
        # Test interfaces
        print("✓ Testing interfaces...")
        from src.interfaces.base_types import NewsArticle, TradingSignal, SignalType, TimeHorizon
        from src.interfaces.news_source_interface import INewsSource
        from src.interfaces.analyzer_interface import IAnalyzer
        print("  ✅ Interfaces imported successfully")
        
        # Test news sources (only mock to avoid dependencies)
        print("✓ Testing news sources...")
        from src.news_sources.base import BaseNewsSource
        from src.news_sources.mock_source import MockNewsSource
        print("  ✅ News sources imported successfully")
        
        # Test analysis modules
        print("✓ Testing analysis modules...")
        from src.analysis.base import BaseAnalysisModule
        print("  ✅ Analysis modules imported successfully")
        
        # Test strategies
        print("✓ Testing strategies...")
        from src.strategies.base import BaseStrategy
        print("  ✅ Strategies imported successfully")
        
        print("\n🎉 All imports successful!")
        return True
        
    except Exception as e:
        print(f"\n❌ Import failed: {e}")
        return False


def test_mock_news_source():
    """Test the mock news source works correctly."""
    print("\nTesting Mock News Source...")
    
    try:
        from src.news_sources.simple_mock import SimpleMockNewsSource
        from datetime import datetime, timedelta
        
        # Create mock source
        mock_source = SimpleMockNewsSource()
        
        # Test basic functionality
        assert mock_source.get_source_name() == "simple_mock"
        assert mock_source.is_available() == True
        
        # Fetch some articles
        articles = mock_source.fetch_news("AAPL", limit=3)
        
        assert len(articles) == 3
        assert all(article.title for article in articles)
        assert all(article.content for article in articles)
        assert all(article.source == "simple_mock" for article in articles)
        
        print("  ✅ Mock news source works correctly")
        print(f"  📰 Generated {len(articles)} test articles for AAPL")
        
        # Show sample article
        sample = articles[0]
        print(f"  📄 Sample: {sample.title[:50]}...")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Mock news source test failed: {e}")
        return False


def test_data_types():
    """Test the data types work correctly."""
    print("\nTesting Data Types...")
    
    try:
        from src.interfaces.base_types import NewsArticle, TradingSignal, SignalType, TimeHorizon
        from datetime import datetime
        
        # Test NewsArticle creation
        article = NewsArticle(
            title="Test Article",
            content="This is test content",
            url="https://example.com/test",
            published_date=datetime.now(),
            source="test_source"
        )
        
        assert article.title == "Test Article"
        assert article.get_age_hours() >= 0
        
        # Test TradingSignal creation
        signal = TradingSignal(
            symbol="AAPL",
            signal_type=SignalType.BUY,
            confidence=0.8,
            time_horizon=TimeHorizon.SHORT_TERM,
            expected_return=0.03,
            risk_score=0.4,
            rationale="Test signal"
        )
        
        assert signal.symbol == "AAPL"
        assert signal.confidence == 0.8
        assert signal.to_dict()['signal_type'] == 'buy'
        
        print("  ✅ Data types work correctly")
        return True
        
    except Exception as e:
        print(f"  ❌ Data types test failed: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("MODULAR STRUCTURE TEST")
    print("=" * 60)
    
    tests_passed = 0
    total_tests = 3
    
    if test_imports():
        tests_passed += 1
    
    if test_mock_news_source():
        tests_passed += 1
    
    if test_data_types():
        tests_passed += 1
    
    print("\n" + "=" * 60)
    print(f"TEST RESULTS: {tests_passed}/{total_tests} passed")
    
    if tests_passed == total_tests:
        print("🎉 ALL TESTS PASSED! The modular structure is working correctly.")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Add your Anthropic API key")
        print("3. Run the full example with real data sources")
    else:
        print("❌ Some tests failed. Check the errors above.")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
"""
HFT Integration Example

This example demonstrates how to use the AI bot's news analysis to generate
HFT strategy configurations that can be used with your HFT bot.
"""

import logging
from pathlib import Path
import sys
from datetime import datetime
from typing import Dict, List

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.analyzer import NewsAnalyzer
from src.core.llm_provider import AnthropicLLMProvider
from src.news_sources.factory import NewsSourceFactory
from src.analysis.sentiment import SentimentAnalysisModule
from src.strategies.hft_config_generator import HFTConfigGenerator, generate_hft_config_from_analysis
from src.interfaces.base_types import TradingSignal, SignalType, TimeHorizon, SentimentResult

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_sample_trading_signals(symbol: str, sentiment_result=None) -> List[TradingSignal]:
    """Create sample trading signals for demonstration."""
    signals = []
    
    if sentiment_result and sentiment_result.sentiment_score > 0.5:
        # Bullish signals
        signals.extend([
            TradingSignal(
                symbol=symbol,
                signal_type=SignalType.BUY,
                confidence=0.8,
                time_horizon=TimeHorizon.SHORT_TERM,
                expected_return=0.025,
                risk_score=0.4,
                rationale="Positive sentiment from news analysis"
            ),
            TradingSignal(
                symbol=symbol,
                signal_type=SignalType.STRONG_BUY,
                confidence=0.75,
                time_horizon=TimeHorizon.MEDIUM_TERM,
                expected_return=0.04,
                risk_score=0.6,
                rationale="Strong bullish sentiment with high confidence"
            )
        ])
    elif sentiment_result and sentiment_result.sentiment_score < -0.5:
        # Bearish signals
        signals.extend([
            TradingSignal(
                symbol=symbol,
                signal_type=SignalType.SELL,
                confidence=0.7,
                time_horizon=TimeHorizon.SHORT_TERM,
                expected_return=-0.02,
                risk_score=0.5,
                rationale="Negative sentiment indicates potential decline"
            ),
            TradingSignal(
                symbol=symbol,
                signal_type=SignalType.STRONG_SELL,
                confidence=0.8,
                time_horizon=TimeHorizon.IMMEDIATE,
                expected_return=-0.035,
                risk_score=0.7,
                rationale="Strong bearish sentiment with immediate action needed"
            )
        ])
    else:
        # Neutral/mixed signals
        signals.extend([
            TradingSignal(
                symbol=symbol,
                signal_type=SignalType.HOLD,
                confidence=0.6,
                time_horizon=TimeHorizon.MEDIUM_TERM,
                expected_return=0.01,
                risk_score=0.3,
                rationale="Mixed sentiment suggests holding current position"
            ),
            TradingSignal(
                symbol=symbol,
                signal_type=SignalType.BUY,
                confidence=0.55,
                time_horizon=TimeHorizon.LONG_TERM,
                expected_return=0.015,
                risk_score=0.4,
                rationale="Slight bullish bias for long-term outlook"
            )
        ])
    
    return signals


def demonstrate_full_integration():
    """Demonstrate the full integration workflow."""
    print("=" * 70)
    print("AI BOT → HFT BOT INTEGRATION EXAMPLE")
    print("=" * 70)
    
    symbol = "RELIANCE"  # Indian stock for NSE
    
    try:
        # Step 1: Initialize AI Analysis System
        print(f"\n1. Setting up AI News Analysis for {symbol}...")
        
        # For demo - using mock data since we don't have API keys in example
        print("   Using mock news analysis for demonstration...")
        
        # Create mock analysis results
        mock_sentiment_result = SentimentResult(
            module_name="sentiment_analysis",
            timestamp=datetime.now(),
            confidence=0.85,
            processing_time_ms=150.0,
            sentiment_score=0.7,  # Positive sentiment
            sentiment_label="bullish",
            key_phrases=["strong quarterly results", "market expansion", "positive outlook"],
            risk_indicators=["market volatility"],
            opportunity_signals=["earnings beat", "new product launch", "market share growth"]
        )
        
        analysis_results = {
            "sentiment_analysis": mock_sentiment_result
        }
        
        print(f"   ✅ Mock sentiment analysis: {mock_sentiment_result.sentiment_label} "
              f"(score: {mock_sentiment_result.sentiment_score:.2f})")
        
        # Step 2: Generate Trading Signals
        print(f"\n2. Generating trading signals based on analysis...")
        
        trading_signals = create_sample_trading_signals(symbol, mock_sentiment_result)
        print(f"   ✅ Generated {len(trading_signals)} trading signals")
        
        for i, signal in enumerate(trading_signals, 1):
            print(f"      {i}. {signal.signal_type.value.upper()} - "
                  f"Confidence: {signal.confidence:.2f}, "
                  f"Expected Return: {signal.expected_return:.1%}")
        
        # Step 3: Generate HFT Strategy Configuration
        print(f"\n3. Generating HFT strategy configuration...")
        
        config_generator = HFTConfigGenerator()
        hft_config = config_generator.generate_config(
            symbol=symbol,
            analysis_results=analysis_results,
            trading_signals=trading_signals,
            exchange="NSE"
        )
        
        print(f"   ✅ Generated strategy: {hft_config.name}")
        print(f"   ✅ Risk level: {hft_config.metadata.get('risk_level', 'unknown')}")
        print(f"   ✅ Average confidence: {hft_config.metadata.get('avg_confidence', 0):.1%}")
        
        # Step 4: Save Configuration
        output_path = Path(__file__).parent.parent.parent / "hftbot" / "config" / f"ai_generated_{symbol.lower()}_strategy.yaml"
        yaml_config = hft_config.to_yaml()
        
        with open(output_path, 'w') as f:
            f.write(yaml_config)
        
        print(f"\n4. HFT Configuration saved to: {output_path}")
        
        # Step 5: Display Generated Configuration
        print(f"\n5. Generated HFT Configuration Preview:")
        print("-" * 50)
        print(yaml_config[:800] + "..." if len(yaml_config) > 800 else yaml_config)
        print("-" * 50)
        
        # Step 6: Show Usage Instructions
        print(f"\n6. Next Steps - How to Use:")
        print(f"   📁 Configuration saved to: {output_path.name}")
        print(f"   🤖 To run your HFT bot with this config:")
        print(f"      cd hftbot")
        print(f"      ./build/hftbot config/{output_path.name}")
        print(f"   📊 Strategy type: {hft_config.name}")
        print(f"   🎯 Target symbol: {symbol} on {hft_config.instruments[0]['exchange']}")
        print(f"   ⚙️  Trading mode: {hft_config.broker['trading_mode']}")
        
        # Step 7: Risk Management Summary
        print(f"\n7. Risk Management Settings:")
        print(f"   💰 Max daily loss: ${hft_config.broker['max_daily_loss']:,.2f}")
        print(f"   📊 Max position size: ${hft_config.broker['max_position_size']:,.2f}")
        print(f"   🎯 Max open positions: {hft_config.settings['max_open_positions']}")
        print(f"   ⚖️  Risk per trade: {hft_config.settings['risk_per_trade']:.1%}")
        
        print("\n" + "=" * 70)
        print("✅ INTEGRATION EXAMPLE COMPLETED SUCCESSFULLY!")
        print("=" * 70)
        
        return True
        
    except Exception as e:
        logger.error(f"Integration example failed: {e}")
        print(f"\n❌ Integration failed: {e}")
        return False


def demonstrate_real_workflow():
    """Demonstrate workflow with real AI analysis (requires API keys)."""
    print("\n" + "=" * 70)
    print("REAL AI ANALYSIS → HFT INTEGRATION WORKFLOW")
    print("=" * 70)
    
    symbol = "AAPL"
    
    # This would require actual API keys
    api_key = "your-anthropic-api-key-here"
    
    if api_key == "your-anthropic-api-key-here":
        print("\n⚠️  To run real analysis, you need to:")
        print("   1. Set your Anthropic API key")
        print("   2. Add news API keys (NewsAPI, Alpha Vantage)")
        print("   3. Update the api_key variable in this function")
        print("\n   For now, using the mock example above.")
        return False
    
    try:
        # Real workflow would look like this:
        print(f"\n1. Initializing real AI analysis for {symbol}...")
        
        # Initialize LLM and analyzer
        llm_provider = AnthropicLLMProvider(api_key)
        analyzer = NewsAnalyzer(llm_provider)
        
        # Add news sources
        mock_source = NewsSourceFactory.create_source('mock')
        analyzer.add_news_source('mock', mock_source)
        
        # Add analysis modules
        sentiment_module = SentimentAnalysisModule(llm_provider)
        analyzer.add_analysis_module(sentiment_module)
        
        print(f"\n2. Fetching real news for {symbol}...")
        news_results = analyzer.fetch_news(symbol, limit=10)
        
        print(f"\n3. Performing AI analysis...")
        all_articles = []
        for articles in news_results.values():
            all_articles.extend(articles)
        
        analysis_results = analyzer.analyze_news(symbol, all_articles)
        
        print(f"\n4. Generating trading signals based on real analysis...")
        # You would implement your signal generation logic here
        
        print(f"\n5. Creating HFT configuration...")
        # Generate config using real results
        
        return True
        
    except Exception as e:
        logger.error(f"Real workflow failed: {e}")
        return False


def main():
    """Main function to run the integration examples."""
    success = True
    
    # Run the demonstration with mock data
    if not demonstrate_full_integration():
        success = False
    
    # Show how real workflow would work
    demonstrate_real_workflow()
    
    if success:
        print(f"\n🎉 Integration setup complete!")
        print(f"Your AI bot can now generate strategy configs for your HFT bot.")
        print(f"\nWorkflow Summary:")
        print(f"1. AI bot analyzes news → generates TradingSignals")
        print(f"2. HFTConfigGenerator creates strategy YAML")
        print(f"3. HFT bot loads config and executes trades")
    
    return 0 if success else 1


if __name__ == "__main__":
    exit(main())
#!/usr/bin/env python3
"""
Example usage of the Stock Discovery Service.
Demonstrates key features and API calls.
"""

import asyncio
import json
import os
import sys
from pathlib import Path

# Add src to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from services.stock_discovery_service import StockDiscoveryService
from services.yfinance_provider import YFinanceProvider
from services.alpha_vantage_provider import AlphaVantageProvider
from services.advanced_screener import AdvancedScreener
from models.instrument import ScreenerCriteria, InstrumentType


def setup_service():
    """Set up the stock discovery service with providers."""
    print("🚀 Setting up Stock Discovery Service...")

    # Initialize the main service
    service = StockDiscoveryService()

    # Add Yahoo Finance provider (always available)
    yf_provider = YFinanceProvider()
    service.add_provider("yfinance", yf_provider, is_default=True)
    print("✅ Added Yahoo Finance provider")

    # Add Alpha Vantage provider if API key is available
    av_api_key = os.getenv("ALPHA_VANTAGE_API_KEY")
    if av_api_key:
        av_provider = AlphaVantageProvider(av_api_key)
        service.add_provider("alphavantage", av_provider)
        print("✅ Added Alpha Vantage provider")
    else:
        print("⚠️  Alpha Vantage API key not found, using Yahoo Finance only")

    return service


def demo_search(service):
    """Demonstrate instrument search functionality."""
    print("\n📊 DEMO: Instrument Search")
    print("=" * 50)

    # Search for Apple
    print("🔍 Searching for 'apple'...")
    results = service.search_instruments("apple", limit=5)

    for instrument in results:
        print(f"  • {instrument.symbol}: {instrument.name}")
        print(f"    Exchange: {instrument.exchange}, Sector: {instrument.sector}")

    # Search for tech companies
    print("\n🔍 Searching for 'microsoft'...")
    results = service.search_instruments("microsoft", limit=3)

    for instrument in results:
        print(f"  • {instrument.symbol}: {instrument.name}")


def demo_market_data(service):
    """Demonstrate market data retrieval."""
    print("\n💹 DEMO: Market Data")
    print("=" * 50)

    symbols = ["AAPL", "MSFT", "GOOGL"]

    print(f"📈 Getting market data for: {', '.join(symbols)}")
    market_data = service.get_market_data_batch(symbols)

    for symbol, data in market_data.items():
        print(f"\n  {symbol}:")
        print(f"    Price: ${data.price:.2f}")
        print(f"    Change: {data.change_percent:.2f}%" if data.change_percent else "    Change: N/A")
        print(f"    Volume: {data.volume:,}" if data.volume else "    Volume: N/A")
        print(f"    Market Status: {data.market_status.value}")


def demo_basic_screening(service):
    """Demonstrate basic stock screening."""
    print("\n🔍 DEMO: Basic Stock Screening")
    print("=" * 50)

    # Screen for high-volume stocks
    print("📊 Screening for high-volume stocks...")
    criteria = ScreenerCriteria(
        min_volume=1000000,
        min_price=10.0,
        exclude_otc=True,
        limit=10
    )

    result = service.screen_stocks(criteria)

    print(f"✅ Found {result.total_matches} stocks (execution time: {result.execution_time_ms:.1f}ms)")

    for instrument in result.instruments[:5]:  # Show first 5
        market_data = result.market_data.get(instrument.symbol)
        print(f"  • {instrument.symbol}: {instrument.name}")
        if market_data:
            print(f"    Price: ${market_data.price:.2f}, Volume: {market_data.volume:,}")


def demo_trending_stocks(service):
    """Demonstrate trending stock discovery."""
    print("\n🚀 DEMO: Trending Stocks")
    print("=" * 50)

    print("📈 Finding trending stocks (high volume + price movement)...")
    result = service.discover_trending_stocks(
        limit=10,
        min_volume=500000,
        min_change_percent=2.0
    )

    print(f"✅ Found {result.total_matches} trending stocks")

    for instrument in result.instruments:
        market_data = result.market_data.get(instrument.symbol)
        if market_data:
            print(f"  • {instrument.symbol}: {instrument.name}")
            print(f"    Price: ${market_data.price:.2f}")
            print(f"    Change: {market_data.change_percent:.2f}%")
            print(f"    Volume: {market_data.volume:,}")
            print()


def demo_sector_analysis(service):
    """Demonstrate sector-based analysis."""
    print("\n🏭 DEMO: Sector Analysis")
    print("=" * 50)

    sector = "Technology"
    print(f"🔍 Analyzing {sector} sector...")

    result = service.discover_sector_stocks(
        sector=sector,
        limit=8,
        min_market_cap=1e9  # $1B minimum market cap
    )

    print(f"✅ Found {result.total_matches} {sector} stocks")

    for instrument in result.instruments:
        market_data = result.market_data.get(instrument.symbol)
        print(f"  • {instrument.symbol}: {instrument.name}")
        print(f"    Industry: {instrument.industry}")
        if market_data:
            print(f"    Price: ${market_data.price:.2f}")


def demo_advanced_screening(service):
    """Demonstrate advanced screening capabilities."""
    print("\n🎯 DEMO: Advanced Screening")
    print("=" * 50)

    # Create advanced screener
    default_provider = service._get_default_provider()
    screener = AdvancedScreener(default_provider)

    # Create momentum screen
    print("🚀 Creating momentum screen...")
    criteria = screener.create_momentum_screen(
        min_change_percent=3.0,
        min_volume=1000000,
        min_price=5.0,
        limit=10
    )

    result = screener.screen_with_advanced_criteria(criteria)

    print(f"✅ Found {result.total_matches} momentum stocks")

    for instrument in result.instruments:
        market_data = result.market_data.get(instrument.symbol)
        if market_data:
            print(f"  • {instrument.symbol}: {instrument.name}")
            print(f"    Momentum: {market_data.change_percent:.2f}%")
            print(f"    Volume: {market_data.volume:,}")


def demo_service_status(service):
    """Demonstrate service status and monitoring."""
    print("\n⚙️  DEMO: Service Status")
    print("=" * 50)

    # Get provider status
    provider_status = service.get_provider_status()
    print("📊 Provider Status:")
    for name, status in provider_status.items():
        availability = "✅ Available" if status['available'] else "❌ Unavailable"
        default = " (Default)" if status.get('is_default') else ""
        print(f"  • {status['name']}: {availability}{default}")

    # Get service statistics
    stats = service.get_service_stats()
    print(f"\n📈 Service Statistics:")
    print(f"  • Total Searches: {stats['total_searches']}")
    print(f"  • Total Screens: {stats['total_screens']}")
    print(f"  • Cache Hit Rate: {stats['cache_hit_rate']:.1f}%")
    print(f"  • Provider Errors: {stats['provider_errors']}")


def main():
    """Run all demos."""
    print("🎯 Stock Discovery Service Demo")
    print("=" * 60)

    try:
        # Set up the service
        service = setup_service()

        # Run demonstrations
        demo_search(service)
        demo_market_data(service)
        demo_basic_screening(service)
        demo_trending_stocks(service)
        demo_sector_analysis(service)
        demo_advanced_screening(service)
        demo_service_status(service)

        print("\n🎉 Demo completed successfully!")
        print("\nTo run the API server:")
        print("  python src/api/fastapi_app.py")
        print("\nTo run the MCP server:")
        print("  python src/api/mcp_server.py")

    except KeyboardInterrupt:
        print("\n👋 Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
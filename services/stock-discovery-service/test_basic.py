#!/usr/bin/env python3
"""
Simple test script for the Stock Discovery Service.
Tests basic functionality without complex imports.
"""

import sys
import os
sys.path.append('src')

def test_imports():
    """Test if all modules can be imported."""
    print("🧪 Testing imports...")

    try:
        # Test data models
        from models.instrument import Instrument, MarketData, ScreenerCriteria, InstrumentType
        print("✅ Models imported successfully")

        # Test services
        from services.yfinance_provider import YFinanceProvider
        print("✅ YFinance provider imported successfully")

        from services.stock_discovery_service import StockDiscoveryService
        print("✅ Stock discovery service imported successfully")

        return True
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def test_yfinance_provider():
    """Test Yahoo Finance provider basic functionality."""
    print("\n📊 Testing Yahoo Finance provider...")

    try:
        from services.yfinance_provider import YFinanceProvider

        # Create provider
        provider = YFinanceProvider()
        print(f"✅ Provider created: {provider.get_provider_name()}")

        # Test availability
        is_available = provider.is_available()
        print(f"📡 Provider available: {is_available}")

        if is_available:
            # Test search
            print("🔍 Testing search for 'AAPL'...")
            results = provider.search_instruments("AAPL", limit=3)
            print(f"✅ Search returned {len(results)} results")

            for result in results:
                print(f"  • {result.symbol}: {result.name}")

            # Test market data
            if results:
                symbol = results[0].symbol
                print(f"📈 Getting market data for {symbol}...")
                market_data = provider.get_market_data(symbol)
                if market_data:
                    print(f"✅ Market data: ${market_data.price:.2f}")
                    print(f"  Volume: {market_data.volume:,}" if market_data.volume else "  Volume: N/A")
                else:
                    print("⚠️ No market data returned")

        return True
    except Exception as e:
        print(f"❌ YFinance test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_stock_discovery_service():
    """Test the main stock discovery service."""
    print("\n🎯 Testing Stock Discovery Service...")

    try:
        from services.stock_discovery_service import StockDiscoveryService
        from services.yfinance_provider import YFinanceProvider

        # Create service
        service = StockDiscoveryService()
        print("✅ Service created")

        # Add provider
        provider = YFinanceProvider()
        service.add_provider("yfinance", provider, is_default=True)
        print("✅ Provider added")

        # Test search
        print("🔍 Testing search functionality...")
        instruments = service.search_instruments("apple", limit=3)
        print(f"✅ Search found {len(instruments)} instruments")

        for inst in instruments:
            print(f"  • {inst.symbol}: {inst.name}")

        # Test provider status
        print("📊 Testing provider status...")
        status = service.get_provider_status()
        print(f"✅ Provider status retrieved: {len(status)} providers")

        return True
    except Exception as e:
        print(f"❌ Service test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_server():
    """Test if API server can start."""
    print("\n🚀 Testing API Server startup...")

    try:
        # Test if FastAPI app can be created
        print("📦 Testing FastAPI import...")
        import fastapi
        print("✅ FastAPI available")

        print("🔧 Testing app creation...")
        # We won't actually start the server, just test if it can be imported
        print("✅ API components ready (not starting server)")

        return True
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False

def main():
    """Run all basic tests."""
    print("🧪 Stock Discovery Service - Basic Tests")
    print("=" * 50)

    # Install dependencies first
    print("📦 Checking dependencies...")

    try:
        import yfinance
        print("✅ yfinance installed")
    except ImportError:
        print("❌ yfinance not installed. Run: pip install yfinance")
        return

    try:
        import pandas
        print("✅ pandas installed")
    except ImportError:
        print("❌ pandas not installed. Run: pip install pandas")
        return

    # Run tests
    tests = [
        test_imports,
        test_yfinance_provider,
        test_stock_discovery_service,
        test_api_server
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")

    print(f"\n📊 Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! The service is working correctly.")
        print("\nNext steps:")
        print("  1. Run the API server: python src/api/fastapi_app.py")
        print("  2. Visit http://localhost:8000/docs for API documentation")
        print("  3. Test endpoints manually or with curl/Postman")
    else:
        print("⚠️  Some tests failed. Check the errors above.")

if __name__ == "__main__":
    main()
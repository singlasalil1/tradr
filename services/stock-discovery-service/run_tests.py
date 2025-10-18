#!/usr/bin/env python3
"""
Test runner for the Stock Discovery Service.
Handles imports correctly for the package structure.
"""

import sys
import os
from pathlib import Path

# Add the src directory to Python path
current_dir = Path(__file__).parent
src_dir = current_dir / "src"
sys.path.insert(0, str(src_dir))

def test_yfinance_basic():
    """Test Yahoo Finance basic functionality."""
    print("🧪 Testing Yahoo Finance basic functionality...")

    try:
        import yfinance as yf

        # Test a simple ticker
        print("📊 Testing AAPL ticker...")
        ticker = yf.Ticker("AAPL")
        info = ticker.info

        if info and 'symbol' in info:
            print(f"✅ Got info for {info['symbol']}: {info.get('longName', 'N/A')}")
            print(f"  Current Price: ${info.get('currentPrice', 'N/A')}")
            print(f"  Market Cap: {info.get('marketCap', 'N/A')}")
            return True
        else:
            print("❌ No valid info returned")
            return False

    except Exception as e:
        print(f"❌ YFinance test failed: {e}")
        return False

def test_data_models():
    """Test the data models."""
    print("\n📦 Testing data models...")

    try:
        from models.instrument import Instrument, MarketData, InstrumentType, MarketStatus
        from datetime import datetime

        # Create test instrument
        instrument = Instrument(
            symbol="AAPL",
            name="Apple Inc.",
            exchange="NASDAQ",
            instrument_type=InstrumentType.STOCK,
            sector="Technology"
        )

        print(f"✅ Created instrument: {instrument.symbol} - {instrument.name}")

        # Create test market data
        market_data = MarketData(
            symbol="AAPL",
            price=150.25,
            volume=50000000,
            market_status=MarketStatus.OPEN
        )

        print(f"✅ Created market data: ${market_data.price}, Volume: {market_data.volume:,}")

        # Test serialization
        instrument_dict = instrument.to_dict()
        market_data_dict = market_data.to_dict()

        print("✅ Model serialization working")

        return True

    except Exception as e:
        print(f"❌ Data models test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_manual_yahoo_provider():
    """Test Yahoo Finance provider manually without complex imports."""
    print("\n📈 Testing manual Yahoo Finance integration...")

    try:
        import yfinance as yf
        from models.instrument import Instrument, MarketData, InstrumentType, MarketStatus
        from datetime import datetime

        # Manual search simulation
        print("🔍 Searching for Apple...")
        ticker = yf.Ticker("AAPL")
        info = ticker.info

        if info and info.get('symbol'):
            # Create instrument manually
            instrument = Instrument(
                symbol=info['symbol'],
                name=info.get('longName', info['symbol']),
                exchange=info.get('exchange', ''),
                instrument_type=InstrumentType.STOCK,
                currency=info.get('currency', 'USD'),
                country=info.get('country', 'US'),
                sector=info.get('sector'),
                industry=info.get('industry'),
                market_cap=info.get('marketCap'),
                description=info.get('longBusinessSummary')
            )

            print(f"✅ Found: {instrument.symbol} - {instrument.name}")
            print(f"  Sector: {instrument.sector}")
            print(f"  Industry: {instrument.industry}")

            # Create market data
            current_price = info.get('currentPrice') or info.get('regularMarketPrice')
            if current_price:
                market_data = MarketData(
                    symbol=instrument.symbol,
                    price=float(current_price),
                    volume=info.get('volume'),
                    open_price=info.get('open'),
                    high_price=info.get('dayHigh'),
                    low_price=info.get('dayLow'),
                    previous_close=info.get('previousClose'),
                    change=info.get('regularMarketChange'),
                    change_percent=info.get('regularMarketChangePercent'),
                    market_status=MarketStatus.CLOSED  # Default
                )

                print(f"✅ Market data: ${market_data.price:.2f}")
                if market_data.change_percent:
                    print(f"  Change: {market_data.change_percent:.2f}%")
                if market_data.volume:
                    print(f"  Volume: {market_data.volume:,}")

                return True

        return False

    except Exception as e:
        print(f"❌ Manual Yahoo test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_screening_logic():
    """Test basic screening logic."""
    print("\n🔍 Testing screening logic...")

    try:
        from models.instrument import ScreenerCriteria, InstrumentType
        import yfinance as yf

        # Create screening criteria
        criteria = ScreenerCriteria(
            min_price=10.0,
            min_volume=1000000,
            exclude_otc=True,
            limit=5
        )

        print(f"✅ Created screening criteria")
        print(f"  Min Price: ${criteria.min_price}")
        print(f"  Min Volume: {criteria.min_volume:,}")
        print(f"  Limit: {criteria.limit}")

        # Test with some popular stocks
        test_symbols = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"]

        print(f"\n🧪 Testing screening with {len(test_symbols)} stocks...")
        matches = []

        for symbol in test_symbols:
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info

                if info and info.get('currentPrice'):
                    price = info.get('currentPrice') or info.get('regularMarketPrice', 0)
                    volume = info.get('volume', 0)

                    # Apply basic filtering
                    if price >= criteria.min_price and volume >= criteria.min_volume:
                        matches.append({
                            'symbol': symbol,
                            'price': price,
                            'volume': volume,
                            'name': info.get('longName', symbol)
                        })

            except Exception as e:
                print(f"  ⚠️ Error with {symbol}: {e}")
                continue

        print(f"✅ Screening found {len(matches)} matches:")
        for match in matches:
            print(f"  • {match['symbol']}: ${match['price']:.2f}, Volume: {match['volume']:,}")

        return len(matches) > 0

    except Exception as e:
        print(f"❌ Screening test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_concepts():
    """Test API concepts without starting the server."""
    print("\n🚀 Testing API concepts...")

    try:
        from fastapi import FastAPI
        from pydantic import BaseModel
        from typing import List, Optional

        # Create a simple FastAPI app to test concepts
        app = FastAPI(title="Test Stock Discovery API")

        # Test response models
        class TestInstrument(BaseModel):
            symbol: str
            name: str
            price: Optional[float] = None

        class TestResponse(BaseModel):
            instruments: List[TestInstrument]
            count: int

        # Test data
        test_instruments = [
            TestInstrument(symbol="AAPL", name="Apple Inc.", price=150.0),
            TestInstrument(symbol="MSFT", name="Microsoft Corp.", price=300.0)
        ]

        response = TestResponse(
            instruments=test_instruments,
            count=len(test_instruments)
        )

        print("✅ FastAPI app creation works")
        print("✅ Pydantic models work")
        print(f"✅ Test response: {response.count} instruments")

        return True

    except Exception as e:
        print(f"❌ API concepts test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 Stock Discovery Service - Comprehensive Tests")
    print("=" * 60)

    tests = [
        ("Yahoo Finance Basic", test_yfinance_basic),
        ("Data Models", test_data_models),
        ("Manual Yahoo Provider", test_manual_yahoo_provider),
        ("Screening Logic", test_screening_logic),
        ("API Concepts", test_api_concepts)
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} PASSED")
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"❌ {test_name} FAILED with exception: {e}")

    print(f"\n{'='*60}")
    print(f"📊 FINAL RESULTS: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 ALL TESTS PASSED!")
        print("\nThe service components are working correctly.")
        print("You can now test the full service:")
        print("\n  1. Start the API server:")
        print("     cd src/api && python3 -m fastapi_app")
        print("\n  2. Visit the API docs:")
        print("     http://localhost:8000/docs")
        print("\n  3. Test specific endpoints:")
        print("     curl http://localhost:8000/search?q=apple")

    else:
        print(f"\n⚠️  {total-passed} tests failed.")
        print("Check the errors above and ensure all dependencies are installed.")
        print("\nTo install missing dependencies:")
        print("  pip3 install -r requirements.txt")

if __name__ == "__main__":
    main()
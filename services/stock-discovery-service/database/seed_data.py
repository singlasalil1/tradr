#!/usr/bin/env python3
"""
Seed stock database with popular stocks data
Uses yfinance for free stock data
"""

import sqlite3
import yfinance as yf
from pathlib import Path
from datetime import datetime
import time

DB_PATH = Path(__file__).parent / "stocks.db"

# Top stocks by market cap and popularity
STOCK_SYMBOLS = [
    # Tech Giants
    'AAPL', 'MSFT', 'GOOGL', 'GOOG', 'AMZN', 'NVDA', 'META', 'TSLA', 'AVGO', 'ORCL',
    'CSCO', 'ADBE', 'CRM', 'AMD', 'INTC', 'QCOM', 'TXN', 'AMAT', 'MU', 'PANW',

    # Financial
    'BRK.B', 'JPM', 'BAC', 'WFC', 'GS', 'MS', 'C', 'AXP', 'SCHW', 'BLK',

    # Healthcare
    'UNH', 'LLY', 'JNJ', 'ABBV', 'MRK', 'PFE', 'TMO', 'ABT', 'DHR', 'BMY',

    # Consumer
    'WMT', 'HD', 'PG', 'KO', 'PEP', 'COST', 'NKE', 'MCD', 'SBUX', 'TGT',

    # Industrial
    'CAT', 'GE', 'HON', 'UPS', 'BA', 'LMT', 'RTX', 'DE', 'MMM', 'EMR',

    # Energy
    'XOM', 'CVX', 'COP', 'SLB', 'EOG', 'MPC', 'PSX', 'VLO', 'OXY', 'HAL',

    # Telecom
    'T', 'VZ', 'TMUS', 'CMCSA', 'DIS', 'NFLX', 'CHTR',

    # Others
    'V', 'MA', 'PYPL', 'SHOP', 'SQ', 'COIN', 'ROKU', 'SNAP', 'PINS', 'UBER',

    # Popular Meme/Growth Stocks
    'GME', 'AMC', 'BBBY', 'PLTR', 'RIVN', 'LCID', 'NIO', 'SOFI', 'HOOD'
]

def seed_stock(symbol):
    """Fetch and insert stock data"""
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info

        # Extract data with fallbacks
        stock_data = {
            'symbol': symbol,
            'name': info.get('longName', info.get('shortName', symbol)),
            'description': info.get('longBusinessSummary', '')[:500] if info.get('longBusinessSummary') else None,
            'sector': info.get('sector'),
            'industry': info.get('industry'),
            'exchange': info.get('exchange'),
            'market_cap': info.get('marketCap'),
            'country': info.get('country'),
            'website': info.get('website'),
            'logo_url': info.get('logo_url'),

            # Price data
            'current_price': info.get('currentPrice') or info.get('regularMarketPrice'),
            'change_percent': info.get('regularMarketChangePercent'),
            'volume': info.get('volume'),
            'day_high': info.get('dayHigh') or info.get('regularMarketDayHigh'),
            'day_low': info.get('dayLow') or info.get('regularMarketDayLow'),
            'week_52_high': info.get('fiftyTwoWeekHigh'),
            'week_52_low': info.get('fiftyTwoWeekLow'),

            # Fundamentals
            'pe_ratio': info.get('trailingPE') or info.get('forwardPE'),
            'dividend_yield': info.get('dividendYield'),
            'beta': info.get('beta'),
            'eps': info.get('trailingEps'),

            # Search text (lowercase for case-insensitive search)
            'search_text': f"{symbol.lower()} {info.get('longName', '').lower()}",
            'popularity': 0
        }

        return stock_data

    except Exception as e:
        print(f"❌ Error fetching {symbol}: {e}")
        return None

def seed_database():
    """Populate database with stock data"""
    print(f"🌱 Seeding database with {len(STOCK_SYMBOLS)} stocks...")
    print(f"   Database: {DB_PATH}\n")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    successful = 0
    failed = 0

    for i, symbol in enumerate(STOCK_SYMBOLS, 1):
        print(f"[{i}/{len(STOCK_SYMBOLS)}] Fetching {symbol}...", end=" ")

        stock_data = seed_stock(symbol)

        if stock_data:
            try:
                cursor.execute('''
                    INSERT OR REPLACE INTO stocks (
                        symbol, name, description, sector, industry, exchange,
                        market_cap, country, website, logo_url,
                        current_price, change_percent, volume,
                        day_high, day_low, week_52_high, week_52_low,
                        pe_ratio, dividend_yield, beta, eps,
                        search_text, popularity, last_updated
                    ) VALUES (
                        ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
                    )
                ''', (
                    stock_data['symbol'],
                    stock_data['name'],
                    stock_data['description'],
                    stock_data['sector'],
                    stock_data['industry'],
                    stock_data['exchange'],
                    stock_data['market_cap'],
                    stock_data['country'],
                    stock_data['website'],
                    stock_data['logo_url'],
                    stock_data['current_price'],
                    stock_data['change_percent'],
                    stock_data['volume'],
                    stock_data['day_high'],
                    stock_data['day_low'],
                    stock_data['week_52_high'],
                    stock_data['week_52_low'],
                    stock_data['pe_ratio'],
                    stock_data['dividend_yield'],
                    stock_data['beta'],
                    stock_data['eps'],
                    stock_data['search_text'],
                    stock_data['popularity'],
                    datetime.now()
                ))

                conn.commit()
                print(f"✅ {stock_data['name']}")
                successful += 1

            except Exception as e:
                print(f"❌ DB Error: {e}")
                failed += 1
        else:
            failed += 1

        # Rate limiting to avoid API blocks
        time.sleep(0.5)

    conn.close()

    print(f"\n{'='*50}")
    print(f"✅ Successfully seeded: {successful} stocks")
    print(f"❌ Failed: {failed} stocks")
    print(f"{'='*50}\n")

    # Display sample
    print("📊 Sample stocks in database:")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT symbol, name, sector, current_price, market_cap
        FROM stocks
        ORDER BY market_cap DESC
        LIMIT 5
    ''')

    for row in cursor.fetchall():
        symbol, name, sector, price, mcap = row
        price_str = f"${price:.2f}" if price else "N/A"
        mcap_str = f"${mcap/1e9:.2f}B" if mcap else "N/A"
        print(f"   {symbol:6} {name:30} {sector:20} {price_str:12} {mcap_str}")

    conn.close()

if __name__ == "__main__":
    import sys

    # Check if yfinance is installed
    try:
        import yfinance
    except ImportError:
        print("❌ yfinance not installed. Installing...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "yfinance"])
        import yfinance

    seed_database()

"""
Database helper for stock search
Provides fast SQLite-based stock search
"""

import sqlite3
from pathlib import Path
from typing import List, Dict, Optional
from contextlib import contextmanager

DB_PATH = Path(__file__).parent / "stocks.db"

@contextmanager
def get_db_connection():
    """Context manager for database connections"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    try:
        yield conn
    finally:
        conn.close()

def search_stocks(query: str, limit: int = 10) -> List[Dict]:
    """
    Search stocks by name or symbol with intelligent ranking

    Args:
        query: Search query (can be partial name or symbol)
        limit: Maximum results to return

    Returns:
        List of stock dictionaries
    """
    query_lower = query.lower()
    query_upper = query.upper()

    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Multi-tier search strategy for best results
        results = cursor.execute('''
            SELECT
                symbol, name, description, sector, industry, exchange,
                current_price, change_percent, volume,
                day_high, day_low, week_52_high, week_52_low,
                market_cap, pe_ratio, dividend_yield, beta, eps
            FROM stocks
            WHERE
                symbol LIKE ? OR
                name LIKE ? OR
                search_text LIKE ?
            ORDER BY
                CASE
                    -- Exact symbol match (highest priority)
                    WHEN symbol = ? THEN 1
                    -- Symbol starts with query
                    WHEN symbol LIKE ? THEN 2
                    -- Name starts with query
                    WHEN LOWER(name) LIKE ? THEN 3
                    -- Symbol contains query
                    WHEN symbol LIKE ? THEN 4
                    -- Name contains query
                    WHEN LOWER(name) LIKE ? THEN 5
                    -- Description contains query
                    ELSE 6
                END,
                market_cap DESC NULLS LAST,
                popularity DESC
            LIMIT ?
        ''', (
            f'%{query_upper}%',  # WHERE conditions
            f'%{query}%',
            f'%{query_lower}%',
            query_upper,          # ORDER BY cases
            f'{query_upper}%',
            f'{query_lower}%',
            f'%{query_upper}%',
            f'%{query_lower}%',
            limit
        )).fetchall()

        # Convert to list of dictionaries
        return [dict(row) for row in results]

def get_stock_by_symbol(symbol: str) -> Optional[Dict]:
    """Get stock details by exact symbol match"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        result = cursor.execute('''
            SELECT
                symbol, name, description, sector, industry, exchange,
                current_price, change_percent, volume,
                day_high, day_low, week_52_high, week_52_low,
                market_cap, country, website, logo_url,
                pe_ratio, dividend_yield, beta, eps
            FROM stocks
            WHERE symbol = ?
        ''', (symbol.upper(),)).fetchone()

        return dict(result) if result else None

def insert_stock(stock_data: Dict) -> bool:
    """Insert or update a stock in the database"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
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
                stock_data.get('symbol'),
                stock_data.get('name'),
                stock_data.get('description'),
                stock_data.get('sector'),
                stock_data.get('industry'),
                stock_data.get('exchange'),
                stock_data.get('market_cap'),
                stock_data.get('country'),
                stock_data.get('website'),
                stock_data.get('logo_url'),
                stock_data.get('current_price'),
                stock_data.get('change_percent'),
                stock_data.get('volume'),
                stock_data.get('day_high'),
                stock_data.get('day_low'),
                stock_data.get('week_52_high'),
                stock_data.get('week_52_low'),
                stock_data.get('pe_ratio'),
                stock_data.get('dividend_yield'),
                stock_data.get('beta'),
                stock_data.get('eps'),
                stock_data.get('search_text'),
                stock_data.get('popularity', 0),
                stock_data.get('last_updated')
            ))
            conn.commit()
            return True
    except Exception as e:
        print(f"Error inserting stock {stock_data.get('symbol')}: {e}")
        return False

def increment_popularity(symbol: str):
    """Increment stock popularity counter when searched"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE stocks
            SET popularity = popularity + 1
            WHERE symbol = ?
        ''', (symbol.upper(),))
        conn.commit()

def get_trending_stocks(limit: int = 10) -> List[Dict]:
    """Get most popular stocks by search count"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        results = cursor.execute('''
            SELECT
                symbol, name, sector, current_price, change_percent, popularity
            FROM stocks
            WHERE popularity > 0
            ORDER BY popularity DESC, market_cap DESC
            LIMIT ?
        ''', (limit,)).fetchall()

        return [dict(row) for row in results]

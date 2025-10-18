"""
Options Database Helper
Provides fast SQLite-based options data management
"""

import sqlite3
from pathlib import Path
from typing import List, Dict, Optional
from contextlib import contextmanager
from datetime import datetime, timedelta
import json

DB_PATH = Path(__file__).parent / "options.db"

@contextmanager
def get_db_connection():
    """Context manager for database connections"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_options_db():
    """Initialize options database with schema"""
    schema_path = Path(__file__).parent / "options_schema.sql"

    with open(schema_path, 'r') as f:
        schema_sql = f.read()

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.executescript(schema_sql)
        conn.commit()

    print(f"✅ Options database initialized at: {DB_PATH}")

# ==================== Option Contracts ====================

def insert_option_contract(contract_data: Dict) -> bool:
    """Insert or update an option contract"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO option_contracts (
                    symbol, underlying, option_type, strike_price, expiry_date,
                    exchange, lot_size, last_price, bid_price, ask_price,
                    bid_qty, ask_qty, volume, open_interest,
                    delta, gamma, theta, vega, rho, iv, last_updated
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                contract_data.get('symbol'),
                contract_data.get('underlying'),
                contract_data.get('option_type'),
                contract_data.get('strike_price'),
                contract_data.get('expiry_date'),
                contract_data.get('exchange', 'NSE'),
                contract_data.get('lot_size', 1),
                contract_data.get('last_price', 0.0),
                contract_data.get('bid_price', 0.0),
                contract_data.get('ask_price', 0.0),
                contract_data.get('bid_qty', 0),
                contract_data.get('ask_qty', 0),
                contract_data.get('volume', 0),
                contract_data.get('open_interest', 0),
                contract_data.get('delta', 0.0),
                contract_data.get('gamma', 0.0),
                contract_data.get('theta', 0.0),
                contract_data.get('vega', 0.0),
                contract_data.get('rho', 0.0),
                contract_data.get('iv', 0.0),
                datetime.now()
            ))
            conn.commit()
            return True
    except Exception as e:
        print(f"Error inserting option contract {contract_data.get('symbol')}: {e}")
        return False

def get_option_chain(underlying: str, expiry_date: str) -> Dict:
    """Get complete option chain for an underlying and expiry"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Get calls
        calls = cursor.execute('''
            SELECT * FROM option_contracts
            WHERE underlying = ? AND expiry_date = ? AND option_type = 'CE'
            ORDER BY strike_price ASC
        ''', (underlying.upper(), expiry_date)).fetchall()

        # Get puts
        puts = cursor.execute('''
            SELECT * FROM option_contracts
            WHERE underlying = ? AND expiry_date = ? AND option_type = 'PE'
            ORDER BY strike_price ASC
        ''', (underlying.upper(), expiry_date)).fetchall()

        # Get chain metadata
        chain_meta = cursor.execute('''
            SELECT * FROM option_chains
            WHERE underlying = ? AND expiry_date = ?
        ''', (underlying.upper(), expiry_date)).fetchone()

        return {
            'underlying': underlying.upper(),
            'expiry_date': expiry_date,
            'underlying_price': chain_meta['underlying_price'] if chain_meta else 0.0,
            'atm_strike': chain_meta['atm_strike'] if chain_meta else 0.0,
            'pcr_oi': chain_meta['pcr_oi'] if chain_meta else 0.0,
            'pcr_volume': chain_meta['pcr_volume'] if chain_meta else 0.0,
            'calls': [dict(row) for row in calls],
            'puts': [dict(row) for row in puts]
        }

def search_options(
    underlying: str = None,
    expiry_date: str = None,
    option_type: str = None,
    strike_min: float = None,
    strike_max: float = None,
    limit: int = 50
) -> List[Dict]:
    """Search options with filters"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        query = "SELECT * FROM option_contracts WHERE 1=1"
        params = []

        if underlying:
            query += " AND underlying = ?"
            params.append(underlying.upper())

        if expiry_date:
            query += " AND expiry_date = ?"
            params.append(expiry_date)

        if option_type:
            query += " AND option_type = ?"
            params.append(option_type.upper())

        if strike_min is not None:
            query += " AND strike_price >= ?"
            params.append(strike_min)

        if strike_max is not None:
            query += " AND strike_price <= ?"
            params.append(strike_max)

        query += " ORDER BY underlying, expiry_date, strike_price LIMIT ?"
        params.append(limit)

        results = cursor.execute(query, params).fetchall()
        return [dict(row) for row in results]

def get_atm_options(underlying: str, expiry_date: str, underlying_price: float) -> Dict:
    """Get ATM call and put options"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Find ATM strike (closest to underlying price)
        result = cursor.execute('''
            SELECT strike_price,
                   ABS(strike_price - ?) as distance
            FROM option_contracts
            WHERE underlying = ? AND expiry_date = ?
            GROUP BY strike_price
            ORDER BY distance ASC
            LIMIT 1
        ''', (underlying_price, underlying.upper(), expiry_date)).fetchone()

        if not result:
            return {'call': None, 'put': None}

        atm_strike = result['strike_price']

        # Get ATM call
        atm_call = cursor.execute('''
            SELECT * FROM option_contracts
            WHERE underlying = ? AND expiry_date = ?
            AND strike_price = ? AND option_type = 'CE'
        ''', (underlying.upper(), expiry_date, atm_strike)).fetchone()

        # Get ATM put
        atm_put = cursor.execute('''
            SELECT * FROM option_contracts
            WHERE underlying = ? AND expiry_date = ?
            AND strike_price = ? AND option_type = 'PE'
        ''', (underlying.upper(), expiry_date, atm_strike)).fetchone()

        return {
            'strike': atm_strike,
            'call': dict(atm_call) if atm_call else None,
            'put': dict(atm_put) if atm_put else None
        }

# ==================== Expiries ====================

def get_active_expiries(underlying: str = None) -> List[Dict]:
    """Get active expiry dates"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        query = "SELECT * FROM option_expiries WHERE is_active = 1"
        params = []

        if underlying:
            query += " AND underlying = ?"
            params.append(underlying.upper())

        query += " ORDER BY expiry_date ASC"

        results = cursor.execute(query, params).fetchall()
        return [dict(row) for row in results]

def add_expiry(underlying: str, expiry_date: str, expiry_type: str = 'monthly') -> bool:
    """Add a new expiry date"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR IGNORE INTO option_expiries (underlying, expiry_date, expiry_type)
                VALUES (?, ?, ?)
            ''', (underlying.upper(), expiry_date, expiry_type))
            conn.commit()
            return True
    except Exception as e:
        print(f"Error adding expiry: {e}")
        return False

def get_nearest_expiry(underlying: str, expiry_type: str = None) -> Optional[str]:
    """Get nearest expiry date for an underlying"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        query = '''
            SELECT expiry_date FROM option_expiries
            WHERE underlying = ? AND is_active = 1 AND expiry_date >= date('now')
        '''
        params = [underlying.upper()]

        if expiry_type:
            query += " AND expiry_type = ?"
            params.append(expiry_type)

        query += " ORDER BY expiry_date ASC LIMIT 1"

        result = cursor.execute(query, params).fetchone()
        return result['expiry_date'] if result else None

# ==================== Option Chains Metadata ====================

def update_option_chain_metadata(
    underlying: str,
    expiry_date: str,
    underlying_price: float,
    atm_strike: float,
    pcr_oi: float = 0.0,
    pcr_volume: float = 0.0
) -> bool:
    """Update option chain metadata (PCR, ATM strike, etc.)"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO option_chains (
                    underlying, expiry_date, underlying_price, atm_strike,
                    pcr_oi, pcr_volume, last_updated
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                underlying.upper(),
                expiry_date,
                underlying_price,
                atm_strike,
                pcr_oi,
                pcr_volume,
                datetime.now()
            ))
            conn.commit()
            return True
    except Exception as e:
        print(f"Error updating chain metadata: {e}")
        return False

def calculate_and_update_pcr(underlying: str, expiry_date: str) -> Dict:
    """Calculate PCR metrics for an option chain"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Calculate PCR based on OI
        pcr_data = cursor.execute('''
            SELECT
                SUM(CASE WHEN option_type = 'CE' THEN open_interest ELSE 0 END) as call_oi,
                SUM(CASE WHEN option_type = 'PE' THEN open_interest ELSE 0 END) as put_oi,
                SUM(CASE WHEN option_type = 'CE' THEN volume ELSE 0 END) as call_volume,
                SUM(CASE WHEN option_type = 'PE' THEN volume ELSE 0 END) as put_volume
            FROM option_contracts
            WHERE underlying = ? AND expiry_date = ?
        ''', (underlying.upper(), expiry_date)).fetchone()

        call_oi = pcr_data['call_oi'] or 0
        put_oi = pcr_data['put_oi'] or 0
        call_volume = pcr_data['call_volume'] or 0
        put_volume = pcr_data['put_volume'] or 0

        pcr_oi = put_oi / call_oi if call_oi > 0 else 0.0
        pcr_volume = put_volume / call_volume if call_volume > 0 else 0.0

        return {
            'pcr_oi': pcr_oi,
            'pcr_volume': pcr_volume,
            'call_oi': call_oi,
            'put_oi': put_oi,
            'call_volume': call_volume,
            'put_volume': put_volume
        }

# ==================== Strategies ====================

def save_strategy(strategy_data: Dict) -> int:
    """Save an option strategy"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO option_strategies (
                    name, strategy_type, underlying, expiry_date,
                    entry_time, exit_time, max_loss, target_profit, legs
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                strategy_data.get('name'),
                strategy_data.get('strategy_type'),
                strategy_data.get('underlying'),
                strategy_data.get('expiry_date'),
                strategy_data.get('entry_time', '09:30'),
                strategy_data.get('exit_time', '15:15'),
                strategy_data.get('max_loss', 0.0),
                strategy_data.get('target_profit', 0.0),
                json.dumps(strategy_data.get('legs', []))
            ))
            conn.commit()
            return cursor.lastrowid
    except Exception as e:
        print(f"Error saving strategy: {e}")
        return -1

def get_strategies(underlying: str = None, strategy_type: str = None) -> List[Dict]:
    """Get saved strategies"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        query = "SELECT * FROM option_strategies WHERE 1=1"
        params = []

        if underlying:
            query += " AND underlying = ?"
            params.append(underlying.upper())

        if strategy_type:
            query += " AND strategy_type = ?"
            params.append(strategy_type)

        query += " ORDER BY created_at DESC"

        results = cursor.execute(query, params).fetchall()

        strategies = []
        for row in results:
            strategy = dict(row)
            strategy['legs'] = json.loads(strategy['legs'])
            strategies.append(strategy)

        return strategies

# ==================== High OI Analysis ====================

def get_high_oi_strikes(underlying: str, expiry_date: str, limit: int = 10) -> List[Dict]:
    """Get strikes with highest open interest (support/resistance levels)"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        results = cursor.execute('''
            SELECT
                strike_price,
                option_type,
                open_interest,
                volume,
                last_price,
                delta
            FROM option_contracts
            WHERE underlying = ? AND expiry_date = ? AND open_interest > 0
            ORDER BY open_interest DESC
            LIMIT ?
        ''', (underlying.upper(), expiry_date, limit)).fetchall()

        return [dict(row) for row in results]

def calculate_max_pain(underlying: str, expiry_date: str) -> Optional[float]:
    """Calculate max pain strike for an expiry"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Get all strikes with OI
        options = cursor.execute('''
            SELECT strike_price, option_type, open_interest
            FROM option_contracts
            WHERE underlying = ? AND expiry_date = ? AND open_interest > 0
        ''', (underlying.upper(), expiry_date)).fetchall()

        if not options:
            return None

        # Get unique strikes
        strikes = sorted(set(opt['strike_price'] for opt in options))

        # Calculate total pain for each strike
        pain_by_strike = {}

        for test_strike in strikes:
            total_pain = 0.0

            for opt in options:
                strike = opt['strike_price']
                oi = opt['open_interest']
                opt_type = opt['option_type']

                if opt_type == 'CE' and test_strike > strike:
                    # Calls are ITM, pain for writers
                    total_pain += (test_strike - strike) * oi
                elif opt_type == 'PE' and test_strike < strike:
                    # Puts are ITM, pain for writers
                    total_pain += (strike - test_strike) * oi

            pain_by_strike[test_strike] = total_pain

        # Find strike with minimum pain
        max_pain_strike = min(pain_by_strike, key=pain_by_strike.get)

        # Update in database
        cursor.execute('''
            UPDATE option_chains
            SET max_pain_strike = ?
            WHERE underlying = ? AND expiry_date = ?
        ''', (max_pain_strike, underlying.upper(), expiry_date))
        conn.commit()

        return max_pain_strike

if __name__ == "__main__":
    init_options_db()

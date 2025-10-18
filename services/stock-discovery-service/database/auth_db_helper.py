"""
Authentication Database Helper
Handles user authentication, sessions, and user-specific data operations
"""

import sqlite3
import json
import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

# Database path
DB_PATH = Path(__file__).parent / "auth.db"

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def init_auth_db():
    """Initialize authentication database with schema"""
    schema_path = Path(__file__).parent / "auth_schema.sql"

    if not schema_path.exists():
        logger.error(f"Schema file not found: {schema_path}")
        return False

    try:
        conn = get_db_connection()
        with open(schema_path, 'r') as f:
            schema = f.read()
        conn.executescript(schema)
        conn.commit()
        conn.close()
        logger.info("Authentication database initialized successfully")
        return True
    except Exception as e:
        logger.error(f"Error initializing auth database: {e}")
        return False

# ============= USER MANAGEMENT =============

def create_user(email: str, name: str, google_id: str, picture: Optional[str] = None) -> Optional[Dict]:
    """Create a new user or update if exists"""
    try:
        conn = get_db_connection()
        user_id = str(uuid.uuid4())
        now = datetime.now()

        # Check if user exists
        existing = conn.execute(
            "SELECT * FROM users WHERE email = ? OR google_id = ?",
            (email, google_id)
        ).fetchone()

        if existing:
            # Update existing user
            conn.execute(
                "UPDATE users SET name = ?, picture = ?, last_login = ? WHERE id = ?",
                (name, picture, now, existing['id'])
            )
            conn.commit()
            user_id = existing['id']
        else:
            # Create new user
            conn.execute(
                """INSERT INTO users (id, email, name, picture, google_id, last_login)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (user_id, email, name, picture, google_id, now)
            )
            conn.commit()

        # Fetch and return user
        user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        conn.close()

        return dict(user) if user else None
    except Exception as e:
        logger.error(f"Error creating/updating user: {e}")
        return None

def get_user_by_id(user_id: str) -> Optional[Dict]:
    """Get user by ID"""
    try:
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        conn.close()
        return dict(user) if user else None
    except Exception as e:
        logger.error(f"Error getting user by ID: {e}")
        return None

def get_user_by_email(email: str) -> Optional[Dict]:
    """Get user by email"""
    try:
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()
        return dict(user) if user else None
    except Exception as e:
        logger.error(f"Error getting user by email: {e}")
        return None

def get_user_by_google_id(google_id: str) -> Optional[Dict]:
    """Get user by Google ID"""
    try:
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE google_id = ?", (google_id,)).fetchone()
        conn.close()
        return dict(user) if user else None
    except Exception as e:
        logger.error(f"Error getting user by Google ID: {e}")
        return None

# ============= SESSION MANAGEMENT =============

def create_session(user_id: str, expires_in_hours: int = 24) -> Optional[str]:
    """Create a new session for user"""
    try:
        conn = get_db_connection()
        session_token = str(uuid.uuid4())
        expires_at = datetime.now() + timedelta(hours=expires_in_hours)

        conn.execute(
            """INSERT INTO user_sessions (id, user_id, expires_at)
               VALUES (?, ?, ?)""",
            (session_token, user_id, expires_at)
        )
        conn.commit()
        conn.close()

        return session_token
    except Exception as e:
        logger.error(f"Error creating session: {e}")
        return None

def validate_session(session_token: str) -> Optional[Dict]:
    """Validate session token and return user if valid"""
    try:
        conn = get_db_connection()

        # Get session
        session = conn.execute(
            """SELECT s.*, u.* FROM user_sessions s
               JOIN users u ON s.user_id = u.id
               WHERE s.id = ? AND s.expires_at > ? AND u.is_active = 1""",
            (session_token, datetime.now())
        ).fetchone()

        if session:
            # Update last activity
            conn.execute(
                "UPDATE user_sessions SET last_activity = ? WHERE id = ?",
                (datetime.now(), session_token)
            )
            conn.commit()

        conn.close()
        return dict(session) if session else None
    except Exception as e:
        logger.error(f"Error validating session: {e}")
        return None

def delete_session(session_token: str) -> bool:
    """Delete a session (logout)"""
    try:
        conn = get_db_connection()
        conn.execute("DELETE FROM user_sessions WHERE id = ?", (session_token,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"Error deleting session: {e}")
        return False

def cleanup_expired_sessions():
    """Delete expired sessions"""
    try:
        conn = get_db_connection()
        conn.execute("DELETE FROM user_sessions WHERE expires_at < ?", (datetime.now(),))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"Error cleaning up sessions: {e}")
        return False

# ============= STRATEGY MANAGEMENT =============

def create_strategy(user_id: str, strategy_data: Dict) -> Optional[str]:
    """Create a new strategy for user"""
    try:
        conn = get_db_connection()
        strategy_id = str(uuid.uuid4())
        now = datetime.now()

        conn.execute(
            """INSERT INTO user_strategies
               (id, user_id, name, symbol, description, strategy_type,
                entry_conditions, exit_conditions, indicators, risk_management,
                broker_config, options_legs, underlying, expiry_date, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                strategy_id,
                user_id,
                strategy_data.get('name'),
                strategy_data.get('symbol'),
                strategy_data.get('description'),
                strategy_data.get('strategyType', 'equity'),
                json.dumps(strategy_data.get('entryConditions', [])),
                json.dumps(strategy_data.get('exitConditions', [])),
                json.dumps(strategy_data.get('indicators', {})),
                json.dumps(strategy_data.get('riskManagement', {})),
                json.dumps(strategy_data.get('broker', {})),
                json.dumps(strategy_data.get('legs', [])),
                strategy_data.get('underlying'),
                strategy_data.get('expiryDate'),
                now,
                now
            )
        )
        conn.commit()
        conn.close()

        return strategy_id
    except Exception as e:
        logger.error(f"Error creating strategy: {e}")
        return None

def get_user_strategies(user_id: str, strategy_type: Optional[str] = None) -> List[Dict]:
    """Get all strategies for a user"""
    try:
        conn = get_db_connection()

        if strategy_type:
            strategies = conn.execute(
                """SELECT * FROM user_strategies
                   WHERE user_id = ? AND strategy_type = ? AND is_active = 1
                   ORDER BY created_at DESC""",
                (user_id, strategy_type)
            ).fetchall()
        else:
            strategies = conn.execute(
                """SELECT * FROM user_strategies
                   WHERE user_id = ? AND is_active = 1
                   ORDER BY created_at DESC""",
                (user_id,)
            ).fetchall()

        conn.close()

        # Convert to dict and parse JSON fields
        result = []
        for strategy in strategies:
            s = dict(strategy)
            # Parse JSON fields
            for field in ['entry_conditions', 'exit_conditions', 'indicators',
                         'risk_management', 'broker_config', 'options_legs']:
                if s.get(field):
                    try:
                        s[field] = json.loads(s[field])
                    except:
                        s[field] = None
            result.append(s)

        return result
    except Exception as e:
        logger.error(f"Error getting user strategies: {e}")
        return []

def get_strategy_by_id(strategy_id: str, user_id: str) -> Optional[Dict]:
    """Get a specific strategy by ID (with user ownership check)"""
    try:
        conn = get_db_connection()
        strategy = conn.execute(
            "SELECT * FROM user_strategies WHERE id = ? AND user_id = ?",
            (strategy_id, user_id)
        ).fetchone()
        conn.close()

        if not strategy:
            return None

        s = dict(strategy)
        # Parse JSON fields
        for field in ['entry_conditions', 'exit_conditions', 'indicators',
                     'risk_management', 'broker_config', 'options_legs']:
            if s.get(field):
                try:
                    s[field] = json.loads(s[field])
                except:
                    s[field] = None

        return s
    except Exception as e:
        logger.error(f"Error getting strategy by ID: {e}")
        return None

def update_strategy(strategy_id: str, user_id: str, strategy_data: Dict) -> bool:
    """Update an existing strategy"""
    try:
        conn = get_db_connection()

        # Check ownership
        existing = conn.execute(
            "SELECT id FROM user_strategies WHERE id = ? AND user_id = ?",
            (strategy_id, user_id)
        ).fetchone()

        if not existing:
            conn.close()
            return False

        # Update
        conn.execute(
            """UPDATE user_strategies
               SET name = ?, symbol = ?, description = ?, strategy_type = ?,
                   entry_conditions = ?, exit_conditions = ?, indicators = ?,
                   risk_management = ?, broker_config = ?, options_legs = ?,
                   underlying = ?, expiry_date = ?, updated_at = ?
               WHERE id = ? AND user_id = ?""",
            (
                strategy_data.get('name'),
                strategy_data.get('symbol'),
                strategy_data.get('description'),
                strategy_data.get('strategyType', 'equity'),
                json.dumps(strategy_data.get('entryConditions', [])),
                json.dumps(strategy_data.get('exitConditions', [])),
                json.dumps(strategy_data.get('indicators', {})),
                json.dumps(strategy_data.get('riskManagement', {})),
                json.dumps(strategy_data.get('broker', {})),
                json.dumps(strategy_data.get('legs', [])),
                strategy_data.get('underlying'),
                strategy_data.get('expiryDate'),
                datetime.now(),
                strategy_id,
                user_id
            )
        )
        conn.commit()
        conn.close()

        return True
    except Exception as e:
        logger.error(f"Error updating strategy: {e}")
        return False

def delete_strategy(strategy_id: str, user_id: str) -> bool:
    """Delete a strategy (soft delete)"""
    try:
        conn = get_db_connection()
        conn.execute(
            "UPDATE user_strategies SET is_active = 0 WHERE id = ? AND user_id = ?",
            (strategy_id, user_id)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"Error deleting strategy: {e}")
        return False

# ============= BACKTEST MANAGEMENT =============

def save_backtest_result(user_id: str, strategy_id: str, backtest_data: Dict) -> Optional[str]:
    """Save backtest results"""
    try:
        conn = get_db_connection()
        backtest_id = str(uuid.uuid4())

        conn.execute(
            """INSERT INTO user_backtests
               (id, user_id, strategy_id, start_date, end_date, initial_capital,
                results, execution_time_ms)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                backtest_id,
                user_id,
                strategy_id,
                backtest_data.get('start_date'),
                backtest_data.get('end_date'),
                backtest_data.get('initial_capital'),
                json.dumps(backtest_data.get('results', {})),
                backtest_data.get('execution_time_ms')
            )
        )
        conn.commit()
        conn.close()

        return backtest_id
    except Exception as e:
        logger.error(f"Error saving backtest result: {e}")
        return None

def get_user_backtests(user_id: str, strategy_id: Optional[str] = None) -> List[Dict]:
    """Get backtest results for user"""
    try:
        conn = get_db_connection()

        if strategy_id:
            backtests = conn.execute(
                """SELECT * FROM user_backtests
                   WHERE user_id = ? AND strategy_id = ?
                   ORDER BY created_at DESC""",
                (user_id, strategy_id)
            ).fetchall()
        else:
            backtests = conn.execute(
                """SELECT * FROM user_backtests
                   WHERE user_id = ?
                   ORDER BY created_at DESC""",
                (user_id,)
            ).fetchall()

        conn.close()

        # Convert to dict and parse results
        result = []
        for backtest in backtests:
            b = dict(backtest)
            if b.get('results'):
                try:
                    b['results'] = json.loads(b['results'])
                except:
                    b['results'] = {}
            result.append(b)

        return result
    except Exception as e:
        logger.error(f"Error getting user backtests: {e}")
        return []

# Initialize database on import
try:
    if not DB_PATH.exists():
        init_auth_db()
        logger.info("Authentication database created")
except Exception as e:
    logger.error(f"Error during auth database initialization: {e}")
